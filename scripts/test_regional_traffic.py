"""In-memory sequences and real GETs against the disposable Circle Match fixture."""
import json
import os
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import test_delivery
from test_venues import IsolatedAppHttpCase
import circlematch_delivery as delivery
from circlematch_region_traffic import RegionTraffic, PROTECTED, WINDOW


def target(i, old=False):
    places = f'Z,A{i}' if old else f'A{i},Z'
    return '/?tab=db&audience=social&c_map=wards&places=' + places


class SequenceTests(unittest.TestCase):
    def setUp(self):
        self.t = 0
        self.reports = []
        self.guard = RegionTraffic(clock=lambda: self.t, emit=self.reports.append)

    def check(self, path, address='192.0.2.1', agent='Mozilla/5.0', **headers):
        return self.guard.check(path, {'User-Agent': agent, **headers}, address,
                                delivery.crawler_kind(agent))

    def test_legacy_and_direct_thresholds_and_expiry(self):
        for i in range(7):
            self.assertEqual(self.check(target(i, i < 3)), 'pass')
        self.assertEqual(self.check(target(7)), 'sequence')
        self.assertEqual(self.check(target(7), '192.0.2.2'), 'pass')
        self.assertEqual(self.check(target(7), agent='Mozilla/5.0 other'), 'pass')
        self.t += WINDOW
        for i in range(15):
            self.assertEqual(self.check(target(i)), 'pass')
        self.assertEqual(self.check(target(15)), 'sequence')
        self.t += WINDOW
        for i in range(23):
            self.assertEqual(self.check('/?tab=db&places=A'+str(i)), 'pass')
        self.assertEqual(self.check('/?tab=db&places=A23'), 'sequence')

    def test_no_count_for_other_browser_signals_or_search(self):
        for key in PROTECTED:
            for i in range(25):
                self.assertEqual(self.check(target(i, True), **{key:'x'}), 'pass', key)
        for agent in ('Googlebot/2.1', 'AdsBot-Google', 'Mozilla/5.0 GoogleOther',
                      'Mozilla/5.0 Google-InspectionTool', 'bingbot', 'Applebot',
                      'OAI-SearchBot', 'ChatGPT-User', 'facebookexternalhit', 'Googlebot AhrefsBot'):
            for i in range(25):
                self.assertEqual(self.check(target(i, True), agent=agent), 'pass', agent)
        for i in range(25):
            self.assertEqual(self.check(target(i, True), None), 'pass')
        self.assertFalse(self.guard.clients)

    def test_same_places_never_inflate_counts(self):
        for i in range(80):
            self.assertEqual(self.check(target(i % 4, i%3==0) + '&page='+str(i)), 'pass')
            self.assertEqual(self.check('/?tab=db&c_map=wards&sport='+str(i)), 'pass')
        self.assertEqual(len(next(iter(self.guard.clients.values()))[1]), 4)

    def test_concurrent_and_capacity(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda i: self.check(target(i)), range(50)))
        self.assertEqual(results.count('pass'), 15)
        self.assertEqual(len(next(iter(self.guard.clients.values()))[1]), 24)
        self.guard = RegionTraffic(capacity=5, clock=lambda: self.t)
        for i in range(30):
            self.check(target(i), '192.0.2.' + str(i+1))
        self.assertEqual(len(self.guard.clients), 5)
        self.assertTrue(all(len(v)<=5 for v in self.guard.distinct.values()))

    def test_aggregates_do_not_contain_identifiers(self):
        for i in range(3):
            self.check(target(i, True), agent='Mozilla/5.0 raw-private-client')
        self.check('/?tab=db&places=raw-private-place', Cookie='secret-cookie')
        self.t = 62
        self.check(target(10))
        report, = self.reports
        for word in ('private', '192.0.2', 'Mozilla', 'secret', 'places=', 'wards', 'social'):
            self.assertNotIn(word, json.dumps(report))
        self.assertEqual(report['counts']['total'], 4)
        self.assertEqual(report['counts']['old_order'], 3)
        self.assertEqual(report['source'], [1, 4])
        self.assertEqual(report['selection'], [4,1])


class RegionHttpTests(IsolatedAppHttpCase):
    call = test_delivery.DeliveryTests.call

    def test_real_routes_and_unshared_empty_denials(self):
        guard = RegionTraffic()
        headers = {'User-Agent':'Mozilla/5.0', 'CF-Connecting-IP':'192.0.2.1'}
        with patch.dict(os.environ, {'RENDER':'true'}), patch.object(delivery, 'REGION_TRAFFIC', guard):
            for i in range(7):
                code, body, hdr = self.call(target(i, True), headers)
                self.assertEqual((code, body), (302,b''))
                self.assertEqual(self.call(hdr['Location'], headers)[0], 200)
            status, body, hdr = self.call(target(7), headers)
            self.assertEqual((status, body), (429, b''))
            self.assertEqual(hdr['Retry-After'], '300')
            for key in ('Cache-Control','CDN-Cache-Control'):
                self.assertIn('no-store', hdr[key])
            path = target(7)
            for ua in ('Googlebot/2.1','AdsBot-Google','Mozilla/5.0 Google-InspectionTool',
                       'bingbot', 'Applebot', 'OAI-SearchBot'):
                self.assertEqual(self.call(path, {**headers, 'User-Agent':ua})[0], 200)
            for k,v in [('Sec-Fetch-User','?1'), ('Accept-Language','ja'),
                        ('Referer','https://www.google.co.jp/'), ('Cookie','test=1')]:
                code, body, hdr = self.call(path, {**headers, k:v})
                self.assertEqual(code, 200)
                self.assertIn(b'id="circle-place-filter"', body)
            for url in ('/', '/?tab=db', '/?tab=db&sport=tennis', '/?tab=db&c_map=japan',
                        '/?tab=db&places=Z&q=example', '/circles', '/social/circles', '/venues',
                        '/healthz','/robots.txt','/sitemap.xml'):
                self.assertEqual(self.call(url, headers)[0], 200, url)
            self.assertEqual(self.call(path, {**headers,'User-Agent':'AhrefsBot'})[:2], (403,b''))
            self.assertEqual(self.call(path, {**headers,'User-Agent':'GPTBot'})[:2], (403,b''))
            with patch.object(guard,'check',side_effect=RuntimeError):
                self.assertEqual(self.call(path, headers)[0], 200)
