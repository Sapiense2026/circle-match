"""Verify the new policy without turning conflicting prices into verified tariffs."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261214 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold, assert_fee_history


class December14VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}

    def test_review_scope_and_unknown_coverage_are_preserved(self):
        self.assertEqual(len(review.REVIEWED_IDS), len(set(review.REVIEWED_IDS)))
        self.assertEqual(len(review.REVIEWED_IDS), 24)
        self.assertEqual(len(self.rows), 1206)
        unknown = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unknown) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unknown + later), 70)
        for ident in review.HOLDS:
            assert_historical_hold(self, self.rows[ident])
        for ident in review.PRICED_RECHECKS:
            self.assertTrue(review.has_price(self.rows[ident]))

    def test_policy_preserves_conditional_refund_and_nontransferability(self):
        policy = self.rows[review.NIIJIMA]['cancellation']
        self.assertEqual(policy, review.reviewed_policies()[0])
        for text in ['原則不還付', '前日まで', '一部又は全部', '確定するわけではありません',
                     '還付率', '当日取消', '雨天時の自動免除は未確認', '譲渡・転貸は禁止',
                     '指定管理', '第14条', '840円', '880円', '推測して設定しません']:
            self.assertIn(text, policy['summary'])

    def test_conflicting_tariffs_and_source_amounts_do_not_become_prices(self):
        row = self.rows[review.NIIJIMA]
        self.assertIsNone(row['price_from'])
        self.assertFalse(row.get('fee_options'))
        self.assertEqual(row['fee_ranges'], [])
        self.assertIn('記載が異なる', row['price_note'])
        self.assertEqual(row['checked_at'], '2026-10-10')

    def test_only_one_policy_is_appended_and_prior_data_is_byte_identical(self):
        for name in ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json',
                     'fee_plans.json', 'closure_reviews.json']:
            path = 'outputs/venues/catalogs/' + name
            old = subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT)
            current = (review.ROOT / path).read_text(encoding='utf-8')
            if name == 'fee_plans.json':
                assert_fee_history(self, json.loads(current), json.loads(old), review.CHECKED)
            else:
                self.assertEqual(current, old.decode())
        path = 'outputs/circle_public_contacts.json'
        self.assertEqual((review.ROOT / path).read_text(encoding='utf-8'),
            subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT).decode())
        path = 'outputs/venues/catalogs/cancellation_policies.json'
        old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
        self.assertFalse(any(r['id'] == review.NIIJIMA for r in old))
        now = json.loads((review.ROOT / path).read_bytes())
        expected = old + review.reviewed_policies()
        self.assertEqual(now[:len(expected)], expected)
        self.assertTrue(all(row['checked_at'] > review.CHECKED for row in now[len(expected):]))

    def test_recording_twice_is_idempotent(self):
        paths = [review.CATALOGS / n for n in ['fee_plans.json', 'cancellation_policies.json', 'closure_reviews.json']]
        before = [p.read_bytes() for p in paths]
        review.main()
        review.main()
        self.assertEqual([p.read_bytes() for p in paths], before)


class December14VenueHttpTests(IsolatedAppHttpCase):
    def test_public_page_and_bounded_api_keep_unknown_prices_and_booking(self):
        row = next(r for r in review.get_catalog()['courts'] if r['id'] == review.NIIJIMA)
        query = {'v_q': row['name']}
        status, body, _ = self.request('/venues?' + urlencode(query))
        self.assertEqual(status, 200)
        for text in [review.SOURCE, review.CHECKED, '前日まで', '一部又は全部', '譲渡・転貸は禁止']:
            self.assertIn(text, body.decode())
        status, body, _ = self.request('/api/venues?' + urlencode({**query, 'view': 'page', 'limit': 5}))
        self.assertEqual(status, 200)
        actual, = json.loads(body)['courts']
        for key in ['id', 'booking_url', 'price_from', 'price_note', 'fee_ranges', 'cancellation']:
            self.assertEqual(actual.get(key), row.get(key))


if __name__ == '__main__':
    unittest.main()
