"""Verify exact official facility identity, units, restrictions and append-only data."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261216 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_fee_history


class December16VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {row['id']: row for row in review.get_catalog()['courts']}

    def test_exact_review_and_first_coverage_counts(self):
        self.assertEqual(len(review.REVIEWED_IDS), len(set(review.REVIEWED_IDS)))
        self.assertEqual(len(review.REVIEWED_IDS), 26)
        self.assertEqual(len(review.PRICED_RECHECKS), 16)
        self.assertEqual(len(review.HOLDS), 8)
        self.assertEqual(len(self.rows), 1206)
        unknown = [row for row in self.rows.values() if not review.has_price(row)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unknown) + len(later), 78)
        self.assertEqual(sum(row['availability_status'] != 'SUSPENDED' for row in unknown + later), 67)
        for fee in review.reviewed_fees():
            row = self.rows[fee['id']]
            self.assertIsNone(row['price_from'])
            self.assertEqual(row['fee_options'], fee['fee_options'])
            self.assertEqual(row['fee_checked_at'], review.CHECKED)

    def test_kozushima_court_night_is_not_an_added_surcharge_or_other_ground(self):
        row = self.rows[review.KOZUSHIMA]
        self.assertEqual(row['fee_ranges'], [dict(unit='庭球場1面・1時間', minimum=600, maximum=1200, tariff_count=2)])
        self.assertEqual([p['amount'] for p in row['fee_options']], [600, 1200])
        for text in ['17時30分', '夜間照明', '加算する別額とは扱いません', '金長運動公園', '申請・認定条件付き',
                     '税区分や追加費用は推測しません', '使用許可']:
            self.assertIn(text, row['fee_note'])
        self.assertTrue(all(p['source_url'] == review.RULE for p in row['fee_options']))

    def test_arakawa_rooms_keep_three_four_hours_and_omit_conflicting_afternoon(self):
        row = self.rows[review.ARAKAWA]
        expected = {f'一般団体・会議室{number}・1室・{hours}時間': (amount, amount)
            for number in [1, 2, 3] for hours, amount in [(3, 400), (4, 500)]}
        self.assertEqual({p['unit']: (p['minimum'], p['maximum']) for p in row['fee_ranges']}, expected)
        self.assertEqual(len(row['fee_options']), 6)
        self.assertTrue(all('午後' not in p['label'] for p in row['fee_options']))
        self.assertTrue(all(p['amount'] > 0 for p in row['fee_options']))
        for text in ['13:40', '13:00', '時間表記が異なる', '高齢者団体', '一般の無料貸切へ転用しません',
                     '団体登録', '営利等目的は不可', '使用料は前納', '取消還付率・天候免除は未確認']:
            self.assertIn(text, row['fee_note'])
        self.assertIsNone(row['cancellation'])

    def test_kozushima_refund_is_conditional_and_transfer_is_prohibited(self):
        policy = self.rows[review.KOZUSHIMA]['cancellation']
        self.assertEqual(policy, review.reviewed_policies()[0])
        for text in ['原則不返還', '前日まで', '全部又は一部', '全額返還が確定するわけではありません',
                     '手数料', '当日取消負担', '雨天時の自動免除は未確認', '届け出', '譲渡・転貸は禁止']:
            self.assertIn(text, policy['summary'])

    def test_originals_contacts_and_complete_ordered_history_survive(self):
        for path in ['outputs/venues/catalogs/' + name for name in
                     ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json', 'closure_reviews.json']] + [
                     'outputs/circle_public_contacts.json']:
            old = subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT)
            self.assertEqual((review.ROOT / path).read_text(encoding='utf-8'), old.decode())
        for name, additions in [('fee_plans.json', review.reviewed_fees()),
                                ('cancellation_policies.json', review.reviewed_policies())]:
            path = 'outputs/venues/catalogs/' + name
            old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
            self.assertFalse({row['id'] for row in old} & {row['id'] for row in additions})
            now = json.loads((review.ROOT / path).read_bytes())
            expected = old + additions
            self.assertEqual(now[:len(expected)], expected)
            self.assertTrue(all(row['checked_at'] > review.CHECKED for row in now[len(expected):]))
            if name == 'fee_plans.json':
                assert_fee_history(self, now, old, '2026-12-15')

    def test_idempotent_recording_does_not_change_any_existing_history(self):
        paths = [review.CATALOGS / name for name in ['fee_plans.json', 'cancellation_policies.json']]
        before = [path.read_bytes() for path in paths]
        review.main()
        review.main()
        self.assertEqual([path.read_bytes() for path in paths], before)


class December16VenueHttpTests(IsolatedAppHttpCase):
    def test_new_fees_and_policy_render_and_preserve_original_booking_urls(self):
        rows = {row['id']: row for row in review.get_catalog()['courts']}
        for ident in [review.KOZUSHIMA, review.ARAKAWA]:
            row = rows[ident]
            query = {'v_q': row['name']}
            status, body, _ = self.request('/venues?' + urlencode(query))
            self.assertEqual(status, 200)
            for text in [row['fee_options'][0]['source_url'], row['booking_url']]:
                self.assertIn(text.replace('&', '&amp;'), body.decode())
            if row['cancellation']:
                self.assertIn(review.CHECKED, body.decode())
            status, body, _ = self.request('/api/venues?' + urlencode({**query, 'view': 'page', 'limit': 5}))
            self.assertEqual(status, 200)
            actual, = json.loads(body)['courts']
            for key in ['id', 'name', 'booking_url', 'price_from', 'price_note', 'fee_options', 'fee_checked_at', 'fee_ranges', 'cancellation']:
                self.assertEqual(actual.get(key), row.get(key))


if __name__ == '__main__':
    unittest.main()
