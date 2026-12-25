"""Search URLs and map navigation, with an isolated server and disposable DB."""
from itertools import permutations
from urllib.parse import parse_qs, urlencode, urlparse

from bs4 import BeautifulSoup

from test_venues import IsolatedAppHttpCase


class RegionUrlTests(IsolatedAppHttpCase):
    def test_all_orders_generate_one_target_per_selection(self):
        from venues.geography import maps
        from venues.region_map import destination
        from circlematch_regions import destination as circle_destination
        wards = list(dict.fromkeys(entry['key'] for entry in maps()['maps']['wards']))
        self.assertEqual(len(wards), 23)
        for build in (lambda places: circle_destination({'tab': ['db']}, '/', 'wards', places),
                      lambda places: destination({}, 'wards', places=places)):
            self.assertEqual(len({build(p) for p in permutations(wards, 3)}), 1771)
            self.assertEqual(build(wards[:3]), build([wards[2], wards[1], wards[2], wards[0]]))

    def test_shared_urls_collapse_once_and_preserve_search(self):
        for path in ('/', '/circles', '/social/circles', '/venues'):
            venue = path == '/venues'
            fields = {'sport': 'テニス', 'v_q' if venue else 'q': '地域 & テスト'}
            fields.update({'v_map': 'wards', 'v_page': '2'} if venue else
                          {'tab': 'db', 'audience': 'social', 'page': '2', 'c_map': 'wards'})
            key = 'v_places' if venue else 'places'
            old = path + '?' + urlencode({**fields, key: ['渋谷区,新宿区', '新宿区']}, doseq=True)
            code, body, headers = self.request(old)
            self.assertEqual((code, body), (302, b''))
            dest = urlparse(headers['Location'])
            self.assertEqual((dest.netloc, dest.path), ('', path))
            self.assertEqual(parse_qs(dest.query), {k: [v] for k, v in
                             {**fields, key: '新宿区,渋谷区'}.items()})
            self.assertEqual(self.request(headers['Location'])[0], 200)

    def test_map_does_not_emit_links_to_growing_combinations(self):
        for path, params, key, selector in [
            ('/', {'tab':'db','c_map':'wards'}, 'places', '#circle-region-picker'),
            ('/venues', {'v_map':'wards'}, 'v_places', '.venue-region-panel')
        ]:
            status, html, _ = self.request(path + '?' + urlencode({**params, key:'新宿区'}))
            self.assertEqual(status, 200)
            soup = BeautifulSoup(html, 'html.parser')
            panel = soup.select_one(selector)
            self.assertIsNotNone(panel)
            for link in panel.select('a[href]'):
                query = parse_qs(urlparse(link['href']).query)
                self.assertNotIn(',', query.get(key, [''])[0])
            if key == 'places':
                button = panel.select_one('button[data-place="渋谷区"]')
                self.assertEqual(button['value'], '新宿区,渋谷区')
                self.assertEqual(soup.find('form', id=button['form'])['action'], '/')
            else:
                self.assertIsNotNone(soup.select_one('#venue-places-filter[multiple]'))

    def test_no_redirect_outside_directory_and_no_unrecognized_fields(self):
        for path in ('/signin', '/api/circles', '/payments', '/admin', '/events',
                     '/auth/callback', '//external.example/venues', '/'):
            self.assertIsNone(self.app.canonical_region_target(urlparse(path), {'places': ['B,A']}))
        self.assertIsNone(self.app.canonical_region_target(urlparse('/venues'),
                          {'places':['B,A'], 'token':['test-only']}))
        from venues.geography import canonical_places
        self.assertEqual(canonical_places(['C,B', ' B , A']), ['A','B','C'])
        self.assertNotIn('000', canonical_places([str(n) for n in range(100,0,-1)] + ['000']))
