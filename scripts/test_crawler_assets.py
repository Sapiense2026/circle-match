"""Public asset followup: bounded automated crawls, fixed host diagnostics."""
import json
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen

import test_crawler_policy as base
import circlematch_delivery as delivery


class HostGroupTests(unittest.TestCase):
    def test_only_exact_known_domains_with_valid_optional_ports_are_classified(self):
        for host in ('circle-match.jp', 'CIRCLE-MATCH.JP:443', 'www.circle-match.jp:80'):
            self.assertEqual(delivery.host_group(host), 'custom-domain')
        for host in ('circle-match.onrender.com', 'CIRCLE-MATCH.ONRENDER.COM:443'):
            self.assertEqual(delivery.host_group(host), 'default-onrender')
        for host in ('circle-match.jp.evil.test', 'evil-circle-match.jp', 'circle-match.jp.',
                     'circle-match.jp:invalid', 'circle-match.jp:70000', 'circle-match.jp:0',
                     'user@circle-match.jp', 'circle-match.jp/path', 'circle-match.jp?token=x',
                     'circle-\nmatch.jp', '[::1]:8000', '', None):
            self.assertEqual(delivery.host_group(host), 'other', repr(host))

    def test_host_labels_preserve_old_record_api_without_recording_host_text(self):
        rows = []
        stats = delivery.DeliveryStats(interval=0, clock=lambda: 0, emit=rows.append)
        stats.record('/assets/secret-file.png?token=never-log', 200, 10, 'GPTBot raw-never-log',
                     host='CIRCLE-MATCH.JP:443', decision='limited_allowed')
        stats.record('/assets/file.png', 200, 20, 'Mozilla/5.0', host='private-host-never-log.example')
        stats.record('/', 200, 1, 'Mozilla/5.0')
        self.assertEqual([r['rows'][0]['host'] for r in rows], ['custom-domain', 'other', 'other'])
        text = json.dumps(rows)
        for raw in ('never-log', 'secret-file', 'CIRCLE-MATCH', 'private-host', 'token='):
            self.assertNotIn(raw, text)


class AssetHandler(base.PublicHandler):
    png = b'\x89PNG\r\n\x1a\n' + b'P' * (732294 - 8)

    def do_GET(self):
        if self.path.split('?', 1)[0].startswith('/assets/'):
            if self.public_crawler_allowed():
                self.send_public(self.png, 'image/png', max_age=86400)
            return
        super().do_GET()


class AssetPolicyHttpTests(base.CrawlerPolicyHttpTests):
    def setUp(self):
        super().setUp()
        self.server.RequestHandlerClass = AssetHandler

    def test_training_png_bytes_enter_same_budget_as_public_html(self):
        self.budget.byte_limit = 700000
        status, body, headers = self.call('/assets/sports/tennis.png?v=never-log', 'meta-externalagent')
        self.assertEqual(status, 200)
        self.assertEqual(len(body), 732294)
        self.assertEqual(self.budget.body_bytes, len(body))
        self.assertEqual(self.stats.rows[-1]['decision'], 'limited_allowed')
        self.assertNotIn('Content-Encoding', headers)
        self.assertEqual(self.call('/', 'meta-externalagent')[0], 429)
        self.assertEqual(self.stats.rows[-1]['limit'], 'daily')
        self.assertEqual(self.call('/assets/sports/tennis.png', 'Mozilla/5.0')[0], 200)

    def test_automated_and_ai_search_assets_are_restricted_but_other_clients_are_not(self):
        self.budget.request_limit = self.search_budget.request_limit = 0
        for agent in ('GPTBot', 'meta-externalagent', 'meta-externalads', 'AhrefsBot',
                      'SemrushBot', 'UnknownSpider', 'OAI-SearchBot', 'meta-webindexer'):
            self.assertEqual(self.call('/assets/club/styles.css', agent)[0], 429, agent)
        for agent in ('Mozilla/5.0', 'Googlebot', 'bingbot', 'Applebot', 'ChatGPT-User',
                      'facebookexternalhit', 'meta-externalfetcher', 'OAI-AdsBot', 'Python/3.14'):
            for _ in range(3):
                self.assertEqual(self.call('/assets/club/styles.css', agent)[0], 200, agent)
                self.assertEqual(self.stats.rows[-1]['decision'], 'not_target')

    def test_search_assets_spend_search_budget_without_spending_training_budget(self):
        self.search_budget.byte_limit = 100
        self.assertEqual(self.call('/assets/hero.png', 'OAI-SearchBot')[0], 200)
        self.assertEqual(self.search_budget.body_bytes, len(AssetHandler.png))
        self.assertEqual(self.budget.body_bytes, 0)
        self.assertEqual(self.call('/assets/hero.png', 'meta-webindexer')[0], 429)
        self.assertEqual(self.stats.rows[-1]['limit'], 'daily')

    def test_preview_assets_keep_old_unrestricted_behavior_when_html_family_is_exhausted(self):
        for _ in range(20):
            self.assertEqual(self.call('/', 'facebookexternalhit')[0], 200)
        self.assertEqual(self.call('/', 'meta-externalfetcher')[0], 429)
        for agent in ('facebookexternalhit', 'meta-externalfetcher'):
            self.assertEqual(self.call('/assets/hero.png', agent)[0], 200)
            self.assertEqual(self.stats.rows[-1]['decision'], 'not_target')
        self.assertEqual(self.call('/', 'facebookexternalhit')[0], 429)

    def test_asset_cookie_and_authorization_exceptions_are_unchanged(self):
        self.budget.request_limit = self.search_budget.request_limit = 0
        for headers, decision in (({'Cookie': 'synthetic-cookie'}, 'exempt_cookie'),
                                   ({'Authorization': 'Basic synthetic'}, 'exempt_authorization')):
            self.assertEqual(self.call('/assets/image.png', 'GPTBot', headers)[0], 200)
            self.assertEqual(self.stats.rows[-1]['decision'], decision)
        self.assertEqual(self.budget.requests, 0)

    def test_asset_conditional_response_keeps_validator_and_zero_byte_accounting(self):
        _, _, headers = self.call('/assets/image.png', 'GPTBot')
        before = self.budget.body_bytes
        self.assertEqual(self.call('/assets/image.png', 'GPTBot', {'If-None-Match': headers['ETag']})[:2], (304, b''))
        self.assertEqual(self.budget.body_bytes, before)
        self.assertEqual(self.budget.requests, 2)

    def test_actual_http_host_reaches_only_fixed_aggregate_labels(self):
        reports = []
        done = threading.Event()

        def emit(report):
            reports.append(report)
            done.set()

        stats = delivery.DeliveryStats(interval=0, emit=emit)
        with patch.object(delivery, 'STATS', stats):
            for host, label in (('CIRCLE-MATCH.JP:443', 'custom-domain'),
                                ('circle-match.onrender.com', 'default-onrender'),
                                ('private-host-never-log.example', 'other')):
                done.clear()
                request = Request(self.base + '/assets/image.png?token=never-log',
                                  headers={'Host': host, 'User-Agent': 'Mozilla/5.0'})
                with urlopen(request, timeout=5) as response:
                    self.assertEqual(response.status, 200)
                    response.read()
                self.assertTrue(done.wait(timeout=3))
                self.assertEqual(reports[-1]['rows'][0]['host'], label)
        self.assertNotIn('never-log', json.dumps(reports))


if __name__ == '__main__':
    unittest.main()
