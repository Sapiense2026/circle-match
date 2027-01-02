"""Crawler controls: deterministic unit tests and loopback HTTP, no external APIs."""
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import gzip
import json
import os
from pathlib import Path
import sys
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'outputs'))
import circlematch_delivery as delivery


class CrawlerPolicyUnitTests(unittest.TestCase):
    def test_training_search_and_user_fetch_have_distinct_fixed_labels(self):
        expected = {
            'GPTBot/1.4': ('openai-crawler', 'openai-training'),
            'OAI-SearchBot/1.4': ('openai-crawler', 'openai-search'),
            'ChatGPT-User/1.0': ('openai-crawler', 'openai-user-fetch'),
            'OAI-AdsBot/1.0': ('crawler', 'openai-ad-check'),
            'meta-externalagent/1.1': ('meta-crawler', 'meta-training'),
            'meta-externalfetcher/1.1': ('meta-crawler', 'meta-user-fetch'),
            'facebookexternalhit/1.1': ('meta-crawler', 'meta-preview'),
            'meta-webindexer/1.1': ('meta-crawler', 'meta-search'),
            'meta-externalads/1.1': ('meta-crawler', 'meta-ads'),
            'AhrefsBot/7.0': ('ahrefs-crawler', 'seo-crawl'),
            'UnknownSpider/1.0': ('crawler', 'generic-crawl'),
        }
        for agent, labels in expected.items():
            with self.subTest(agent=agent):
                self.assertEqual((delivery.client_group(agent), delivery.crawler_kind(agent)), labels)
        self.assertEqual(delivery.crawler_kind('GPTBot OAI-SearchBot'), 'openai-training')

    def test_two_per_minute_refills_without_source_address_state(self):
        now = [0]
        limiter = delivery.CatalogLimiter(clock=lambda: now[0], limits=(2, 2))
        self.assertTrue(limiter.allow('meta-crawler', False))
        self.assertTrue(limiter.allow('meta-crawler', False))
        self.assertFalse(limiter.allow('meta-crawler', False))
        now[0] = 29
        self.assertFalse(limiter.allow('meta-crawler', False))
        now[0] = 30
        self.assertTrue(limiter.allow('meta-crawler', False))
        self.assertTrue(limiter.allow('openai-crawler', False))

    def test_daily_request_budget_is_atomic_and_shared(self):
        budget = delivery.CrawlerDailyBudget(clock=lambda: 0, requests=7, body_bytes=1000)
        with ThreadPoolExecutor(max_workers=12) as pool:
            results = list(pool.map(lambda _: budget.allow(), range(100)))
        self.assertEqual(sum(results), 7)
        self.assertEqual(budget.requests, 7)

    def test_daily_body_budget_rolls_on_utc_day_not_backward_clock(self):
        now = [86399]
        budget = delivery.CrawlerDailyBudget(clock=lambda: now[0], requests=10, body_bytes=100)
        self.assertTrue(budget.allow())
        budget.record_body(100)
        self.assertFalse(budget.allow())
        self.assertEqual(budget.retry_after(), 1)
        now[0] = 86400
        self.assertTrue(budget.allow())
        self.assertEqual((budget.requests, budget.body_bytes), (1, 0))
        budget.record_body(100)
        now[0] = 10
        self.assertFalse(budget.allow())
        self.assertEqual(budget.body_bytes, 100)

    def test_daily_request_cap_independent_of_byte_count(self):
        budget = delivery.CrawlerDailyBudget(clock=lambda: 10, requests=2, body_bytes=100)
        self.assertTrue(budget.allow())
        self.assertTrue(budget.allow())
        self.assertFalse(budget.allow())
        self.assertEqual(budget.body_bytes, 0)

    def test_stats_old_signature_and_new_dimensions_never_record_secrets(self):
        now = [0]
        reports = []
        stats = delivery.DeliveryStats(interval=1, clock=lambda: now[0], emit=reports.append)
        stats.record('/circles/private-slug?token=private-token', 200, 90,
                     'ChatGPT-User raw-private-agent')
        now[0] = 2
        stats.record('/?email=private@example.test', 429, 60, 'meta-externalagent raw-private-agent',
                     decision='limited_denied', encoding='identity', limit='daily')
        text = json.dumps(reports)
        for value in ('private', 'token', 'example.test', 'raw-', 'ChatGPT-User'):
            self.assertNotIn(value, text)
        rows = reports[0]['rows']
        self.assertEqual(sum(row['body_bytes'] for row in rows), 150)
        self.assertEqual({row['crawler'] for row in rows}, {'openai-user-fetch', 'meta-training'})
        self.assertIn('daily', {row['limit'] for row in rows})

    def test_invalid_diagnostic_values_cannot_create_unbounded_labels(self):
        reports = []
        stats = delivery.DeliveryStats(interval=0, clock=lambda: 0, emit=reports.append)
        stats.record('/unknown?token=never-log', 200, 1, 'Mozilla/5.0 never-log',
                     decision='never-log', encoding='never-log', limit='never-log')
        row = reports[0]['rows'][0]
        self.assertEqual((row['guard'], row['encoding'], row['limit']), ('not_target', 'other', 'none'))
        self.assertNotIn('never-log', json.dumps(reports))


class CaptureStats:
    def __init__(self):
        self.rows = []
        self.ready = threading.Condition()

    def record(self, path, status, size, user_agent, **dimensions):
        with self.ready:
            self.rows.append({'route': delivery.route_group(path), 'status': status,
                              'body_bytes': size, **dimensions})
            self.ready.notify_all()


class PublicHandler(delivery.DeliveryMixin, BaseHTTPRequestHandler):
    body = b'Public listing body. ' * 200

    def log_message(self, *args):
        pass

    def do_GET(self):
        if not self.public_crawler_allowed():
            return
        path = self.path.split('?', 1)[0]
        if path in delivery.CRAWLER_PUBLIC_CATALOGS and not self.catalog_allowed(True):
            return
        if delivery.public_document(path) or path in delivery.CRAWLER_PUBLIC_CATALOGS:
            if not self.headers.get('Cookie') and not self.headers.get('Authorization'):
                self.send_public(self.body, 'text/html; charset=utf-8')
                return
        self.send_private()

    def do_POST(self):
        # The real app does not enter the GET guard on POST. Also verify that
        # an accidental future call would not intercept auth/payment writes.
        if self.public_crawler_allowed():
            self.send_private()

    def send_private(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', '7')
        self.end_headers()
        self.wfile.write(b'private')


class CrawlerPolicyHttpTests(unittest.TestCase):
    def setUp(self):
        self.stats = CaptureStats()
        self.budget = delivery.CrawlerDailyBudget(clock=lambda: 0, requests=120, body_bytes=2 * 1024 * 1024)
        self.search_budget = delivery.CrawlerDailyBudget(clock=lambda: 0, requests=600, body_bytes=20 * 1024 * 1024)
        for value in (
                patch.dict(os.environ, {'RENDER': 'true'}),
                patch.object(delivery, 'STATS', self.stats),
                patch.object(delivery, 'CRAWLER_DAILY_BUDGET', self.budget),
                patch.object(delivery, 'CRAWLER_LIMITER', delivery.CatalogLimiter(clock=lambda: 0, limits=(2, 2))),
                patch.object(delivery, 'CRAWLER_FAMILY_LIMITER', delivery.CatalogLimiter(clock=lambda: 0, limits=(20, 20))),
                patch.object(delivery, 'SEARCH_CRAWLER_LIMITER', delivery.CatalogLimiter(clock=lambda: 0, limits=(2, 2))),
                patch.object(delivery, 'SEARCH_CRAWLER_DAILY_BUDGET', self.search_budget),
                patch.object(delivery, 'LIMITER', delivery.CatalogLimiter())):
            value.start()
            self.addCleanup(value.stop)
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), PublicHandler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.base = 'http://127.0.0.1:' + str(self.server.server_port)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)

    def call(self, path='/', agent='Mozilla/5.0', headers=None, method='GET'):
        previous = len(self.stats.rows)
        request = Request(self.base + path, headers={'User-Agent': agent, **(headers or {})},
                          data=b'' if method == 'POST' else None, method=method)
        try:
            response = urlopen(request, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            result = response.status, response.read(), response.headers
        with self.stats.ready:
            self.assertTrue(self.stats.ready.wait_for(lambda: len(self.stats.rows) > previous, timeout=3))
        return result

    def test_training_fetches_are_rejected_even_with_available_budget(self):
        for agent in ('Mozilla/5.0 (compatible; GPTBot/1.4; +https://openai.com/gptbot)',
                      'meta-externalagent/1.1', 'GpTbOt', 'META-EXTERNALAGENT',
                      'GPTBot OAI-SearchBot'):
            for path in ('/', '/?tab=db&places=example', '/circles/sample',
                         '/assets/hero-court.png', '/api/venues', '/sitemap.xml'):
                with self.subTest(agent=agent, path=path):
                    code, body, headers = self.call(path, agent)
                    self.assertEqual((code, body, headers['Content-Length']), (403, b'', '0'))
                    self.assertEqual(headers['Cache-Control'], 'no-store')
                    self.assertEqual(headers['CDN-Cache-Control'], 'no-store')
                    self.assertNotIn('Retry-After', headers)
                    self.assertEqual(self.stats.rows[-1]['decision'], 'training_denied')
                    self.assertEqual(self.stats.rows[-1]['body_bytes'], 0)
        self.assertEqual(self.budget.requests, 0)
        self.assertEqual(self.search_budget.requests, 0)

    def test_training_opt_out_preserves_policy_and_health_checks(self):
        for agent in ('GPTBot', 'meta-externalagent'):
            for header in ({'Cookie': 'test=1'}, {'If-None-Match': '*'}, {'Accept-Encoding': 'gzip'}):
                self.assertEqual(self.call('/', agent, header)[:2], (403, b''))
            for path in ('/robots.txt', '/healthz'):
                self.assertEqual(self.call(path, agent)[0], 200)
            self.assertEqual(self.call('/api/payments/webhook', agent, method='POST')[0], 200)
        self.assertEqual(self.call('/', 'ExampleGPTBotPreview')[0], 200)

    def test_distributed_ads_share_family_rate(self):
        for address in ('192.0.2.1', '192.0.2.2'):
            self.assertEqual(self.call(agent='meta-externalads',
                                      headers={'CF-Connecting-IP': address})[0], 200)
        status, body, headers = self.call(agent='meta-externalads',
                                         headers={'CF-Connecting-IP': '192.0.2.3'})
        self.assertEqual(status, 429)
        self.assertEqual(json.loads(body)['error'], 'crawler_rate_limit')
        self.assertEqual(headers['Cache-Control'], 'no-store')
        self.assertEqual(self.stats.rows[-1]['decision'], 'limited_denied')
        self.assertEqual(self.stats.rows[-1]['limit'], 'minute')

    def test_search_user_fetch_and_previews_never_consume_restricted_budget(self):
        self.budget.request_limit = 0
        protected = {
            'Googlebot': 'protected_search', 'AdsBot-Google': 'protected_search',
            'Mediapartners-Google': 'protected_search', 'bingbot': 'protected_search',
            'Applebot': 'protected_search', 'ChatGPT-User': 'user_preview',
            'facebookexternalhit': 'user_preview', 'meta-externalfetcher': 'user_preview',
            'OAI-AdsBot': 'protected_service', 'CircleMatch-Access-Check': 'protected_service',
        }
        for agent, decision in protected.items():
            for _ in range(3):
                self.assertEqual(self.call(agent=agent)[0], 200, agent)
                self.assertEqual(self.stats.rows[-1]['decision'], decision)
        self.assertEqual(self.budget.requests, 0)

    def test_ai_search_stays_available_with_separate_rate_and_daily_budget(self):
        self.budget.request_limit = 0
        for agent in ('OAI-SearchBot', 'meta-webindexer'):
            for _ in range(2):
                self.assertEqual(self.call(agent=agent)[0], 200)
                self.assertEqual(self.stats.rows[-1]['decision'], 'protected_search')
            status, _, headers = self.call(agent=agent)
            self.assertEqual(status, 429)
            self.assertEqual(headers['Retry-After'], '30')
            self.assertEqual(self.stats.rows[-1]['limit'], 'minute')
        self.assertEqual(self.budget.requests, 0)
        self.assertEqual(self.search_budget.requests, 4)

    def test_search_daily_cap_does_not_block_user_preview_or_ordinary_search(self):
        self.search_budget.request_limit = 0
        self.assertEqual(self.call(agent='OAI-SearchBot')[0], 429)
        self.assertEqual(self.stats.rows[-1]['limit'], 'daily')
        for agent in ('ChatGPT-User', 'facebookexternalhit', 'Googlebot'):
            self.assertEqual(self.call(agent=agent)[0], 200)

    def test_user_fetch_and_preview_keep_twenty_per_minute_legacy_family_ceiling(self):
        for index in range(20):
            agent = 'facebookexternalhit' if index % 2 else 'meta-externalfetcher'
            self.assertEqual(self.call(agent=agent)[0], 200)
        status, _, headers = self.call(agent='facebookexternalhit')
        self.assertEqual(status, 429)
        self.assertEqual(headers['Retry-After'], '3')
        self.assertEqual(self.stats.rows[-1]['limit'], 'family')
        self.assertEqual(self.call(agent='Mozilla/5.0')[0], 200)
        self.assertEqual(self.budget.requests, 0)

    def test_purpose_split_cannot_increase_existing_openai_family_capacity(self):
        for _ in range(18):
            self.assertEqual(self.call(agent='ChatGPT-User')[0], 200)
        self.assertEqual(self.call(agent='OAI-SearchBot')[0], 200)
        self.assertEqual(self.call(agent='GPTBot')[0], 403)
        self.assertEqual(self.call(agent='ChatGPT-User')[0], 200)
        self.assertEqual(self.call(agent='ChatGPT-User')[0], 429)
        self.assertEqual(self.stats.rows[-1]['limit'], 'family')

    def test_rejected_training_flood_does_not_spend_preview_family_tokens(self):
        for _ in range(12):
            self.assertEqual(self.call(agent='meta-externalagent')[0], 403)
        for _ in range(20):
            self.assertEqual(self.call(agent='facebookexternalhit')[0], 200)
        self.assertEqual(self.budget.requests, 0)

    def test_authenticated_and_browser_requests_bypass_exhausted_budget(self):
        self.budget.request_limit = 0
        for extra, decision in (({'Cookie': 'cm_session=not-a-real-session'}, 'exempt_cookie'),
                                ({'Authorization': 'Basic not-a-real-credential'}, 'exempt_authorization')):
            for _ in range(4):
                status, _, headers = self.call('/venues', 'SemrushBot', extra)
                self.assertEqual(status, 200)
                self.assertEqual(self.stats.rows[-1]['decision'], decision)
                self.assertEqual(headers['Cache-Control'], 'no-store')
        for _ in range(4):
            self.assertEqual(self.call('/venues', 'Mozilla/5.0')[0], 200)
            self.assertEqual(self.stats.rows[-1]['decision'], 'not_target')
        self.assertEqual(self.budget.requests, 0)

    def test_private_auth_payment_and_share_routes_bypass_rate_budget(self):
        self.budget.request_limit = 0
        paths = ('/healthz', '/api/me', '/api/notifications/unread', '/auth/google/callback',
                 '/events/new', '/events/event/apply', '/events/event/guest', '/events/event',
                 '/invitations/private-link', '/api/payments/webhook', '/api/payments/connect-webhook')
        for path in paths:
            self.assertEqual(self.call(path, 'SemrushBot')[0], 200, path)
            self.assertEqual(self.stats.rows[-1]['decision'], 'not_target')
        for path in ('/api/auth/supabase', '/api/payments/webhook', '/settings', '/'):
            self.assertEqual(self.call(path, 'SemrushBot', method='POST')[0], 200, path)
            self.assertEqual(self.stats.rows[-1]['decision'], 'not_target')
        self.assertEqual(self.budget.requests, 0)

    def test_global_daily_request_budget_spans_crawler_families(self):
        self.budget.request_limit = 2
        self.assertEqual(self.call(agent='SemrushBot')[0], 200)
        self.assertEqual(self.call(agent='meta-externalads')[0], 200)
        status, body, headers = self.call(agent='AhrefsBot')
        self.assertEqual(status, 429)
        self.assertEqual(json.loads(body)['error'], 'crawler_daily_budget')
        self.assertGreater(int(headers['Retry-After']), 0)
        self.assertEqual(self.stats.rows[-1]['limit'], 'daily')
        self.assertEqual(self.call(agent='ChatGPT-User')[0], 200)

    def test_daily_byte_ledger_counts_actual_compressed_body_and_blocks_next_request(self):
        self.budget.byte_limit = 1
        status, encoded, headers = self.call(agent='SemrushBot', headers={'Accept-Encoding': 'gzip'})
        self.assertEqual(status, 200)
        self.assertEqual(gzip.decompress(encoded), PublicHandler.body)
        self.assertEqual(headers['Content-Encoding'], 'gzip')
        self.assertEqual(self.budget.body_bytes, len(encoded))
        self.assertLess(self.budget.body_bytes, len(PublicHandler.body))
        self.assertEqual(self.stats.rows[-1]['encoding'], 'gzip')
        self.assertEqual(self.call(agent='meta-externalads')[0], 429)
        self.assertEqual(self.stats.rows[-1]['encoding'], 'identity')

    def test_conditional_304_counts_zero_body_but_still_a_request(self):
        _, _, headers = self.call(agent='SemrushBot', headers={'Accept-Encoding': 'gzip'})
        before = self.budget.body_bytes
        status, body, _ = self.call(agent='SemrushBot', headers={
            'Accept-Encoding': 'gzip', 'If-None-Match': headers['ETag']})
        self.assertEqual((status, body), (304, b''))
        self.assertEqual(self.budget.body_bytes, before)
        self.assertEqual(self.budget.requests, 2)
        self.assertEqual(self.stats.rows[-1]['body_bytes'], 0)

    def test_public_catalogs_share_crawler_guard_but_private_api_does_not(self):
        self.budget.request_limit = 0
        for path in ('/api/venues?view=page', '/api/tennis-courts'):
            self.assertEqual(self.call(path, 'SemrushBot')[0], 429)
            self.assertEqual(self.call(path, 'Mozilla/5.0')[0], 200)
        self.assertEqual(self.call('/api/me', 'SemrushBot')[0], 200)

    def test_no_new_limit_outside_render_deployment(self):
        self.budget.request_limit = 0
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(self.call(agent='GPTBot')[0], 200)
        self.assertEqual(self.budget.requests, 0)

    def test_diagnostic_failure_does_not_change_response_or_lose_byte_accounting(self):
        recorded = threading.Event()

        class BrokenStats:
            def record(self, *args, **kwargs):
                recorded.set()
                raise OSError('synthetic diagnostic failure')

        with patch.object(delivery, 'STATS', BrokenStats()):
            request = Request(self.base + '/', headers={'User-Agent': 'SemrushBot', 'Accept-Encoding': 'gzip'})
            with urlopen(request, timeout=5) as response:
                self.assertEqual(response.status, 200)
                body = response.read()
            self.assertTrue(recorded.wait(timeout=3))
        self.assertEqual(self.budget.body_bytes, len(body))
        self.assertEqual(gzip.decompress(body), PublicHandler.body)


if __name__ == '__main__':
    unittest.main()
