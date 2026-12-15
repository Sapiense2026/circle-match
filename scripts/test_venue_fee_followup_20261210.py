"""Check the sourced court policy and exact preservation of all prior data."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261210 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold, assert_fee_history


class December10VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}

    def test_scope_and_price_coverage_are_unchanged(self):
        self.assertEqual(len(review.REVIEWED_IDS), len(set(review.REVIEWED_IDS)))
        self.assertEqual(len(review.REVIEWED_IDS), 26)
        self.assertEqual(len(review.PRICED_RECHECKS), 18)
        self.assertEqual(len(self.rows), 1206)
        unknown = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unknown) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unknown + later), 70)
        for ident in review.HOLDS:
            assert_historical_hold(self, self.rows[ident])
        for ident in review.PRICED_RECHECKS:
            self.assertTrue(review.has_price(self.rows[ident]))

    def test_deadline_full_payment_and_weather_have_exact_scope(self):
        policy = self.rows[review.NISHISUGAMO]['cancellation']
        self.assertEqual(policy, review.reviewed_policies()[0])
        self.assertEqual(policy['source_url'], review.SOURCE)
        self.assertEqual(policy['checked_at'], review.CHECKED)
        for text in ['庭球場貸切', '1週間前の同一曜日', '登録カード', '電話のみの取消',
                     '使用料・照明料を全額負担', '利用当日の利用時間前', '8時30分以降',
                     '利用1時間前', '全額還付', '確認していません', '営利利用不可', '一部変更注記']:
            self.assertIn(text, policy['summary'])

    def test_original_catalogs_tariffs_contacts_and_closures_remain_byte_identical(self):
        for path in ['outputs/venues/catalogs/' + name for name in
                     ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json', 'fee_plans.json', 'closure_reviews.json']] + [
                     'outputs/circle_public_contacts.json']:
            original = subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT)
            current = (review.ROOT / path).read_text(encoding='utf-8')
            if path.endswith('/fee_plans.json'):
                assert_fee_history(self, json.loads(current), json.loads(original), review.CHECKED)
            else:
                self.assertEqual(current, original.decode('utf-8'))
        path = 'outputs/venues/catalogs/cancellation_policies.json'
        original = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
        now = json.loads((review.ROOT / path).read_bytes())
        expected = original + review.reviewed_policies()
        self.assertEqual(now[:len(expected)], expected)
        self.assertTrue(all(r['checked_at'] > review.CHECKED for r in now[len(expected):]))
        self.assertFalse(any(r['id'] == review.NISHISUGAMO for r in original))

    def test_tariffs_and_booking_link_are_not_relabelled_as_new(self):
        row = self.rows[review.NISHISUGAMO]
        self.assertEqual(row['fee_checked_at'], '2026-10-25')
        self.assertEqual(row['fee_ranges'], [dict(unit='庭球場1面・1時間（単価）',
            minimum=1000, maximum=1000, tariff_count=1)])
        self.assertTrue(row['booking_url'].startswith('https://www.city.toshima.lg.jp/'))
        self.assertIsNone(row['price_from'])

    def test_repeated_recording_is_idempotent(self):
        paths = [review.CATALOGS / n for n in ['fee_plans.json', 'cancellation_policies.json', 'closure_reviews.json']]
        before = [p.read_bytes() for p in paths]
        review.main()
        review.main()
        self.assertEqual([p.read_bytes() for p in paths], before)


class December10VenueHttpTests(IsolatedAppHttpCase):
    def test_server_rendered_policy_and_filtered_api_preserve_original_tariffs(self):
        expected = next(r for r in review.get_catalog()['courts'] if r['id'] == review.NISHISUGAMO)
        query = {'v_q': expected['name']}
        status, body, _ = self.request('/venues?' + urlencode(query))
        self.assertEqual(status, 200)
        for text in [review.SOURCE, review.CHECKED, '1週間前の同一曜日', '使用料・照明料を全額負担', '一部変更注記']:
            self.assertIn(text, body.decode())
        status, body, _ = self.request('/api/venues?' + urlencode({**query, 'view': 'page', 'limit': 5}))
        self.assertEqual(status, 200)
        actual, = json.loads(body)['courts']
        for key in ['id', 'name', 'booking_url', 'fee_options', 'fee_checked_at', 'fee_ranges', 'cancellation']:
            self.assertEqual(actual.get(key), expected.get(key))


if __name__ == '__main__':
    unittest.main()
