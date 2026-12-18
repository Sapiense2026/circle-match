"""Social sport landing pages keep html.escape bound to the module."""
from unittest.mock import patch
from urllib.parse import urlencode

from test_venues import IsolatedAppHttpCase


class SocialSportHttpTests(IsolatedAppHttpCase):
    def test_social_sport_pages_render_without_shadowing_escape(self):
        for query in ('', '?' + urlencode({'sport': 'テニス'}), '?' + urlencode({'sport': '不明'})):
            with self.opener.open(self.base + '/social/sports' + query, timeout=10) as response:
                self.assertEqual(response.status, 200)
                page = response.read().decode()
            self.assertIn('社会人サークル', page)
            self.assertIn('/social/circles', page)
            self.assertIn('audience=social', page)
            self.assertIn('rel="canonical" href="https://circle-match.jp/social/sports"', page)

    def test_contact_fields_remain_html_escaped_and_university_page_still_works(self):
        with patch.object(self.app, 'CONTACT_EMAIL', 'test<&>"@example.test'):
            page = self.app.render_social_sport_html('テニス').decode()
        self.assertIn('test&lt;&amp;&gt;&quot;@example.test', page)
        self.assertNotIn('test<&>"@example.test', page)
        with self.opener.open(self.base + '/sports?' + urlencode({'sport': 'テニス'}), timeout=10) as response:
            self.assertEqual(response.status, 200)
