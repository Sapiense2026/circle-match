"""Keep observed calendar prices, weekday restrictions and old data distinct."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261215 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import assert_fee_history, later_first_prices


class December15VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {row['id']: row for row in review.get_catalog()['courts']}

    def test_exact_scope_and_first_time_coverage(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 24)
        self.assertEqual(len(review.PRICED_RECHECKS), 18)
        self.assertEqual(len(review.HOLDS), 5)
        self.assertEqual(len(self.rows), 1206)
        unknown = [row for row in self.rows.values() if not review.has_price(row)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unknown) + len(later), 80)
        self.assertEqual(sum(row['availability_status'] != 'SUSPENDED' for row in unknown + later), 69)
        for ident in review.HOLDS:
            self.assertFalse(review.has_price(self.rows[ident]))
        row = self.rows[review.IVY]
        self.assertIsNone(row['price_from'])
        self.assertEqual(row['fee_checked_at'], review.CHECKED)
        self.assertEqual(row['fee_ranges'], [dict(unit='Web・砂入り人工芝1面・60分',
            minimum=2200, maximum=2200, tariff_count=1)])
        self.assertEqual(row['fee_options'], review.reviewed_fees()[0]['fee_options'])

    def test_observed_price_does_not_invent_general_or_unavailable_rates(self):
        row = self.rows[review.IVY]
        for text in ['2026年12月13～19日', '全曜日・全時間帯', '2025年6月', '日曜・祝日',
                     '貸出なし', '税込区分・照明の追加有無は未確認', 'フリーコーチ']:
            self.assertIn(text, row['fee_note'])
        self.assertEqual([plan['amount'] for plan in row['fee_options']], [2200])
        self.assertTrue(all(plan['source_url'] == review.SOURCE for plan in row['fee_options']))

    def test_web_cancellation_channel_weather_and_conflict_are_explicit(self):
        policy = self.rows[review.IVY]['cancellation']
        self.assertEqual(policy, review.reviewed_policies()[0])
        for text in ['7日前', '0%', '6日前～前日', '50%', '当日0時', '100%', '無断不使用',
                     '電話', '開始1時間前', '自己判断', '3日前半額', '表記差', 'Web予約', '付保適用外']:
            self.assertIn(text, policy['summary'])

    def test_only_two_records_are_appended_and_every_original_survives(self):
        for name in ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json', 'closure_reviews.json']:
            path = 'outputs/venues/catalogs/' + name
            old = subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT)
            self.assertEqual((review.ROOT / path).read_text(encoding='utf-8'), old.decode())
        path = 'outputs/circle_public_contacts.json'
        self.assertEqual((review.ROOT / path).read_text(encoding='utf-8'),
            subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT).decode())
        for name, additions in [('fee_plans.json', review.reviewed_fees()),
                                ('cancellation_policies.json', review.reviewed_policies())]:
            path = 'outputs/venues/catalogs/' + name
            old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
            self.assertFalse(any(row['id'] == review.IVY for row in old))
            now = json.loads((review.ROOT / path).read_bytes())
            expected = old + additions
            self.assertEqual(now[:len(expected)], expected)
            self.assertTrue(all(row['checked_at'] > review.CHECKED for row in now[len(expected):]))

    def test_history_helper_rejects_rewrites_and_undated_additions(self):
        old = review.reviewed_fees()
        assert_fee_history(self, old, old, review.CHECKED)
        for current in [[], [{**old[0], 'fee_note': 'changed'}], old + old]:
            with self.assertRaises(AssertionError):
                assert_fee_history(self, current, old, review.CHECKED)

    def test_recording_twice_is_idempotent(self):
        paths = [review.CATALOGS / name for name in ['fee_plans.json', 'cancellation_policies.json']]
        before = [path.read_bytes() for path in paths]
        review.main()
        review.main()
        self.assertEqual([path.read_bytes() for path in paths], before)


class December15VenueHttpTests(IsolatedAppHttpCase):
    def test_scoped_tariff_and_policy_render_in_page_and_bounded_api(self):
        row = next(row for row in review.get_catalog()['courts'] if row['id'] == review.IVY)
        query = {'v_q': row['name']}
        status, body, _ = self.request('/venues?' + urlencode(query))
        self.assertEqual(status, 200)
        for text in [review.SOURCE, review.CHECKED, '日曜・祝日', 'Web予約', '6日前～前日']:
            self.assertIn(text, body.decode())
        status, body, _ = self.request('/api/venues?' + urlencode({**query, 'view': 'page', 'limit': 5}))
        self.assertEqual(status, 200)
        actual, = json.loads(body)['courts']
        for key in ['id', 'name', 'booking_url', 'price_from', 'price_note', 'fee_options',
                    'fee_ranges', 'cancellation']:
            self.assertEqual(actual.get(key), row.get(key))


if __name__ == '__main__':
    unittest.main()
