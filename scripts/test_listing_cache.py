"""Anonymous directory transfer policy; disposable HTTP server and SQLite only."""
import gzip
import hashlib
import json
from unittest.mock import patch

import test_delivery
from test_venues import IsolatedAppHttpCase
import circlematch_delivery as delivery


class ListingCacheTests(IsolatedAppHttpCase):
    call = test_delivery.DeliveryTests.call

    def test_known_public_routes_browser_and_shared_cache(self):
        for path, ttl in [('/', 300), ('/?tab=db&audience=university&page=1', 300),
                          ('/venues', 3600), ('/venues?v_sort=name_desc&v_page=2', 3600)]:
            with self.subTest(path=path):
                headers = {'Accept-Encoding': 'gzip'}
                status, content, first = self.call(path, headers)
                self.assertEqual(status, 200)
                self.assertNotIn('Set-Cookie', first)
                self.assertIn('Cookie', first['Vary'])
                self.assertIn('Authorization', first['Vary'])
                self.assertIn('max-age=60,', first['Cache-Control'])
                self.assertIn(f'max-age={ttl},', first.get('CDN-Cache-Control', ''))
                self.assertIn(b'</html>', gzip.decompress(content))
                code, empty, second = self.call(path, {**headers, 'If-None-Match': first['ETag']})
                self.assertEqual((code, empty), (304, b''))
                self.assertEqual(second['CDN-Cache-Control'], first['CDN-Cache-Control'])

    def test_keep_credentials_errors_and_sensitive_paths_out(self):
        for path in ['/', '/?tab=db', '/venues']:
            for creds in [{'Cookie': 'cm_session=invalid'}, {'Authorization': 'Basic invalid'},
                          {'Cookie': ''}, {'Authorization': ''}]:
                _, _, headers = self.call(path, creds)
                self.assertNotIn('CDN-Cache-Control', headers)
                self.assertIn('no-store', headers['Cache-Control'])
        for path in ['/api/me', '/signin', '/payments', '/events', '/circles', '/?sport=baseball',
                     '/?tab=db&q=keyword', '/venues?email=test', '/?tab=db&tab=events']:
            self.assertNotIn('CDN-Cache-Control', self.call(path)[2])
        with patch.object(self.app, 'search_circles', side_effect=ValueError('unavailable')):
            self.assertNotIn('CDN-Cache-Control', self.call('/?tab=db')[2])

    def test_initial_db_rows_are_sent_once_and_filter_script_is_shared(self):
        row = {'circle_name': 'One unique result', 'circle_id': 'example'}
        with patch.object(self.app, 'search_circles', return_value=[row]):
            page = self.call('/?tab=db')[1].decode()
        self.assertEqual(page.count('One unique result'), 1)
        self.assertIn('/invitations/new?circle_id=example', page)
        self.assertNotIn('initialCircles', page)
        path = self.app.DIRECTORY_SCRIPT_PATH
        for listing in (page, self.call('/events')[1].decode()):
            self.assertIn(f'src="{path}"', listing)
            self.assertLess(listing.index('const pageTab='), listing.index(path))
        status, raw, headers = self.call(path, {'Accept-Encoding': 'gzip'})
        js = gzip.decompress(raw)
        self.assertEqual(status, 200)
        self.assertIn(hashlib.sha256(js).hexdigest(), path)
        self.assertIn('max-age=31536000', headers['Cache-Control'])
        self.assertIn('javascript', headers['Content-Type'])
        self.assertNotIn(b'__CLUB_SPORTS__', js)
        self.assertIn(b'/api/circles?limit=24', js)
        self.assertIn(b'/api/events?', js)
        self.assertEqual(self.call(path, method='POST')[0], 405)
        self.assertEqual(self.call('/assets/directory.' + '0'*64 + '.js')[0], 404)

    def test_listing_breakdown_has_no_user_values(self):
        reports = []
        stats = delivery.DeliveryStats(interval=0, emit=reports.append)
        for path in ['/', '/?tab=db&sport=never-log', '/venues?v_area=never-log',
                     '/?sport=never-log', '/?token=never-log', '/venues?' + 'x='*513]:
            stats.record(path, 200, 100, 'Mozilla/5.0')
        self.assertEqual([s['rows'][0]['listing'] for s in reports],
                         ['home', 'db', 'venue_filter', 'events_or_region', 'other_query', 'long_query'])
        self.assertNotIn('never-log', json.dumps(reports))

    def test_map_geometry_round_trip_all_layers_and_filters(self):
        from xml.etree import ElementTree
        from venues.geography import maps, shapes
        files, _ = self.app.shape_assets()
        for stage, entries in maps()['maps'].items():
            refs = ElementTree.fromstring('<g>' + shapes(stage, entries) + '</g>')
            url = refs[0].attrib['href'].split('#')[0]
            code, data, h = self.call(url)
            self.assertEqual((code, data), (200, files[url]))
            self.assertIn(hashlib.sha256(data).hexdigest(), url)
            self.assertIn('max-age=31536000', h['Cache-Control'])
            self.assertIn('image/svg+xml', h['Content-Type'])
            self.assertEqual(self.call(url, method='POST')[0], 405)
            paths = {e.attrib['id']: e.attrib['d'] for e in ElementTree.fromstring(data).iter()
                     if e.tag.endswith('}path')}
            self.assertEqual([paths[e.attrib['href'].split('#')[1]] for e in refs],
                             [e['d'] for e in entries])
        self.assertEqual(self.call('/assets/region-shapes.unknown.svg')[0], 404)
        self.assertEqual(delivery.listing_policy('/?tab=db&places=A&c_map=japan'), ('db_map', 300))
        self.assertEqual(delivery.listing_policy('/venues?v_map=tama'), ('venue_map', 3600))
        self.assertEqual(delivery.listing_policy('/venues?v_map=tama&v_q=keyword'), ('keyword', None))
        for target in ('/?tab=db', '/venues', '/?tab=db&c_map=kansai', '/venues?v_map=tokyo'):
            code, page, _ = self.call(target)
            self.assertEqual(code, 200)
            if target.startswith('/?'):
                self.assertIn(b'circle-map-choice', page)
                self.assertNotIn(b'<use href="/assets/region-shapes.', page)
                code, data, _ = self.call('/api/circle-map?path=%2F&' + target[2:])
                self.assertEqual(code, 200)
                page = json.loads(data)['html'].encode()
            self.assertIn(b'<use href="/assets/region-shapes.', page)
