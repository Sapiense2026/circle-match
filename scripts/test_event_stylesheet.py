"""Shared stylesheet regression checks on disposable SQLite/loopback HTTP only."""
import ast
import gzip
import hashlib
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request

from test_venues import IsolatedAppHttpCase


class EventStylesheetTests(IsolatedAppHttpCase):
    def call(self, path, headers=None, method='GET'):
        try:
            response = self.opener.open(Request(self.base + path, headers=headers or {}, method=method), timeout=15)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.read(), response.headers

    def test_exact_original_css_order_and_document_reconstruction(self):
        fixture = Path(__file__).with_name('fixtures') / 'event_shell_original.py'
        tree = ast.parse(fixture.read_text(encoding='utf-8'))
        original = self.app.EVENT_BASE_CSS + self.app.EVENT_UX_CSS
        baseline_hash = fixture.with_suffix('.css.sha256').read_text(encoding='ascii').strip()
        self.assertEqual(hashlib.sha256(original.encode('utf-8')).hexdigest(), baseline_hash)
        self.assertEqual(self.app.EVENT_STYLESHEET_BYTES, original.encode('utf-8'))
        old_function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'event_shell')
        namespace = dict(vars(self.app))
        exec(compile(ast.Module(body=[old_function], type_ignores=[]), '<baseline-event-shell>', 'exec'), namespace)
        old = namespace['event_shell']('比較<&', '<section>same body</section>', '<script>/*same*/</script>')
        new = self.app.event_shell('比較<&', '<section>same body</section>', '<script>/*same*/</script>')
        link = '<link rel="stylesheet" href="' + self.app.EVENT_STYLESHEET_PATH + '">'
        self.assertEqual(new.count(link), 1)
        self.assertEqual(new.replace(link, '<style>' + original + '</style>'), old)
        self.assertLess(new.index(link), new.index('</head>'))

    def test_content_hash_tracks_exact_combined_bytes(self):
        expected = hashlib.sha256(self.app.EVENT_STYLESHEET_BYTES).hexdigest()
        self.assertEqual(self.app.EVENT_STYLESHEET_PATH, '/assets/event-shell.' + expected + '.css')
        self.assertNotEqual(expected, hashlib.sha256(self.app.EVENT_STYLESHEET_BYTES + b' ').hexdigest())

    def test_asset_gzip_etag_and_public_cache(self):
        path = self.app.EVENT_STYLESHEET_PATH
        status, body, headers = self.call(path, {'Accept-Encoding': 'gzip'})
        self.assertEqual(status, 200)
        self.assertEqual(headers['Content-Encoding'], 'gzip')
        self.assertEqual(gzip.decompress(body), self.app.EVENT_STYLESHEET_BYTES)
        self.assertIn('text/css', headers['Content-Type'])
        self.assertIn('public, max-age=31536000', headers['Cache-Control'])
        self.assertIn('Accept-Encoding', headers['Vary'])
        self.assertNotIn('Set-Cookie', headers)
        code, empty, conditional = self.call(path, {'Accept-Encoding': 'gzip', 'If-None-Match': headers['ETag']})
        self.assertEqual((code, empty), (304, b''))
        self.assertEqual(conditional['ETag'], headers['ETag'])
        identity = self.call(path)
        self.assertEqual(identity[1], self.app.EVENT_STYLESHEET_BYTES)
        self.assertNotEqual(identity[2]['ETag'], headers['ETag'])

    def test_static_css_does_not_change_personal_document_cache(self):
        for headers in ({'Cookie': 'cm_session=invalid'}, {'Authorization': 'Basic invalid'}):
            self.assertEqual(self.call(self.app.EVENT_STYLESHEET_PATH, headers)[1], self.app.EVENT_STYLESHEET_BYTES)
            status, _, personal = self.call('/settings', {**headers, 'If-None-Match': '*'})
            self.assertEqual(status, 200)
            self.assertIn('no-store', personal['Cache-Control'])
            self.assertNotIn('ETag', personal)

    def test_exact_route_only_and_post_is_read_only(self):
        self.assertEqual(self.call(self.app.EVENT_STYLESHEET_PATH, method='POST')[0], 405)
        self.assertEqual(self.call('/assets/event-shell.' + '0' * 64 + '.css')[0], 404)
        self.assertEqual(self.call('/assets/venues/tennis.js')[0], 200)

    def test_representative_html_payload_savings(self):
        status, body, _ = self.call('/venues')
        self.assertEqual(status, 200)
        new = body.decode('utf-8')
        link = '<link rel="stylesheet" href="' + self.app.EVENT_STYLESHEET_PATH + '">'
        self.assertIn(link, new)
        baseline = new.replace(link, '<style>' + self.app.EVENT_STYLESHEET_BYTES.decode('utf-8') + '</style>').encode('utf-8')
        result = {'page': '/venues', 'baselineIdentityBytes': len(baseline), 'candidateIdentityBytes': len(body),
                  'savedIdentityBytesPerWarmNavigation': len(baseline) - len(body),
                  'baselineGzipBytes': len(gzip.compress(baseline, compresslevel=6, mtime=0)),
                  'candidateGzipBytes': len(gzip.compress(body, compresslevel=6, mtime=0)),
                  'cssIdentityBytes': len(self.app.EVENT_STYLESHEET_BYTES),
                  'cssGzipBytes': len(gzip.compress(self.app.EVENT_STYLESHEET_BYTES, compresslevel=6, mtime=0))}
        self.assertGreater(result['savedIdentityBytesPerWarmNavigation'], 32000)
        self.assertGreater(result['baselineGzipBytes'] - result['candidateGzipBytes'], 5000)


if __name__ == '__main__':
    import unittest
    unittest.main()
