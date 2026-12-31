"""The homepage stays usable with JS off, credentials present or a failed map request."""
import gzip
import hashlib
import json
from unittest.mock import patch
from urllib.parse import urlencode
from bs4 import BeautifulSoup

import test_delivery
from test_venues import IsolatedAppHttpCase


class TopDeliveryTests(IsolatedAppHttpCase):
    call = test_delivery.DeliveryTests.call

    def test_home_styles_exact_order_cache_and_safe_fallback(self):
        app = self.app
        path = app.TOP_STYLESHEET_PATH
        status, compressed, headers = self.call(path, {'Accept-Encoding':'gzip'})
        css = gzip.decompress(compressed)
        self.assertEqual((status, css), (200, app.TOP_STYLESHEET_BYTES))
        self.assertIn(hashlib.sha256(css).hexdigest(), path)
        self.assertIn('max-age=31536000', headers['Cache-Control'])
        self.assertNotIn('Set-Cookie', headers)
        self.assertEqual(self.call(path, {'Accept-Encoding':'gzip','If-None-Match':headers['ETag']})[:2], (304,b''))
        self.assertEqual(self.call(path, method='POST')[0], 405)
        self.assertEqual(self.call('/assets/top.'+'0'*64+'.css')[0], 404)
        self.assertEqual(app.bundle_top_styles(b'<head></head>'), b'<head></head>')
        parts = [app.EVENT_STYLESHEET_BYTES, b'a.brand::before{', b'[data-notification-header]{',
                 app._PREF_CSS, app.public_content.CSS.encode()]
        indices = [css.index(fragment) for fragment in parts]
        self.assertEqual(indices, sorted(indices))
        for url in ('/', '/?tab=db', '/?tab=db&c_map=tokyo'):
            with self.subTest(url=url):
                status, light, _ = self.call(url)
                self.assertEqual(status, 200)
                self.assertIn(path.encode(), light)
                self.assertIn(b'/assets/settings/preferences.js?', light)
                self.assertIn(b'/assets/club/styles.css?', light)
                self.assertNotIn(b'<style id="cm-content-style">', light)
                self.assertIn(b'rel="icon"', light)
                with patch.object(app, 'bundle_top_styles', lambda body:body):
                    original = self.call(url)[1]
                self.assertEqual(app.bundle_top_styles(original), light)
                self.assertGreater(len(gzip.compress(original,6))-len(gzip.compress(light,6)), 1100)

    def test_picker_no_script_and_api_equivalence(self):
        for stage, choice in [('japan','関東'), ('kanto','東京都'), ('tokyo','23区'), ('wards','新宿区')]:
            params={'tab':'db', 'audience':'university', 'places':choice, 'c_map':stage}
            with self.subTest(stage=stage):
                url='/?'+urlencode(params)
                status, body, _=self.call(url)
                self.assertEqual(status,200)
                soup=BeautifulSoup(body, 'html.parser')
                root=soup.select_one('#circle-region-picker')
                self.assertFalse(root.select('svg'))
                self.assertEqual(soup.select_one('#circle-place-filter')['action'],'/')
                status, data, headers=self.call('/api/circle-map?path=%2F&'+urlencode(params),{'Accept-Encoding':'gzip'})
                self.assertEqual(status,200)
                self.assertEqual(headers['Cache-Control'],'no-store')
                markup=json.loads(gzip.decompress(data))['html']
                full=BeautifulSoup(markup,'html.parser')
                self.assertTrue(full.select('svg .circle-map-shape.is-active'))
                self.assertEqual(root.select('.circle-map-choice'), full.select('.circle-map-choice'))
                self.assertTrue(root.select('.circle-map-choice.is-active'))
                lean=json.loads(root['data-state'])
                original=json.loads(full.select_one('#circle-region-picker')['data-state'])
                for place in [*lean['selected'],*(el['data-place'] for el in root.select('button[data-place]'))]:
                    while place in original['parents']:
                        self.assertEqual(lean['parents'][place],original['parents'][place])
                        place=lean['parents'][place]
                self.assertLess(len(gzip.compress(str(root).encode(),6)), len(gzip.compress(markup.encode(),6)))

    def test_map_compression_limited_to_anonymous_and_public_map(self):
        path='/api/circle-map?path=%2F&tab=db&c_map=wards'
        identity=self.call(path)[1]
        for extra in ({'Cookie':'cm_session=expired'},{'Authorization':'Basic example'},{'Accept-Encoding':'gzip;q=0'}):
            code, body, headers=self.call(path,{'Accept-Encoding':'gzip',**extra})
            self.assertEqual((code,body),(200,identity))
            self.assertNotIn('Content-Encoding',headers)
            self.assertEqual(headers['Cache-Control'],'no-store')
        self.assertNotIn('Content-Encoding',self.call('/api/me',{'Accept-Encoding':'gzip'})[2])
        for path in ('/','/?tab=db&c_map=wards'):
            _, body, h=self.call(path,{'Accept-Encoding':'gzip','Cookie':'cm_session=invalid'})
            self.assertIn('no-store',h['Cache-Control'])
            self.assertNotIn('CDN-Cache-Control',h)
            self.assertNotIn('Content-Encoding',h)
            self.assertIn(self.app.TOP_STYLESHEET_PATH.encode(),body)
