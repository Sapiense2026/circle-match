"""Preserve legacy pricing while publishing two facility-specific cancellation sources."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261205 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold, assert_fee_history


class December5VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}

    def test_scope_and_unknown_prices_are_not_guessed(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 26)
        self.assertEqual(len(review.PRICED_RECHECKS), 20)
        self.assertEqual(len(review.HOLDS), 6)
        self.assertEqual(len(self.rows), 1206)
        unknown = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unknown) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unknown + later), 70)
        for ident in review.HOLDS:
            assert_historical_hold(self, self.rows[ident])

    def test_sunlife_keeps_operator_scope_and_unknown_refund(self):
        policy = self.rows[review.SUNLIFE]['cancellation']
        self.assertEqual(policy, review.reviewed_policies()[0])
        self.assertEqual(policy['source_url'], review.SUNLIFE_GUIDE)
        for phrase in ['予約システム', '翌月以降の1ヵ月間', '翌月以降3カ月間', '読み替えません',
                       '取消料の金額', '還付条件', '天候免除', '営利を目的とする利用はできません']:
            self.assertIn(phrase, policy['summary'])

    def test_chofu_is_indoor_group_guide_not_other_facility_or_pool(self):
        policy = self.rows[review.CHOFU]['cancellation']
        self.assertEqual(policy, review.reviewed_policies()[1])
        self.assertEqual(policy['source_url'], review.CHOFU_GUIDE)
        for phrase in ['2026年11月発行', '大・小体育室と会議室', '当日のキャンセルで1ヶ月間',
                       '無断キャンセルで3ヶ月間', '事前取消の締切', '未確認', '当日払い',
                       '利用者名簿', '活動するメンバー全員', '営利', '雨天免除']:
            self.assertIn(phrase, policy['summary'])

    def test_all_prior_catalogs_tariffs_contacts_and_policy_history_survive(self):
        for path in ['outputs/venues/catalogs/tokyo_tennis.json', 'outputs/venues/catalogs/tokyo_sports.json',
                     'outputs/venues/catalogs/tokyo_expansion.json', 'outputs/venues/catalogs/fee_plans.json',
                     'outputs/circle_public_contacts.json']:
            old = subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT)
            current = (review.ROOT / path).read_text(encoding='utf-8')
            if path.endswith('/fee_plans.json'):
                assert_fee_history(self, json.loads(current), json.loads(old), review.CHECKED)
            else:
                self.assertEqual(current, old.decode('utf-8'))
        path = 'outputs/venues/catalogs/cancellation_policies.json'
        old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
        now = json.loads((review.ROOT / path).read_bytes())
        expected = old + review.reviewed_policies()
        self.assertEqual(now[:len(expected)], expected)
        self.assertTrue(all(r['checked_at'] > review.CHECKED for r in now[len(expected):]))
        self.assertFalse({review.SUNLIFE, review.CHOFU} & {r['id'] for r in old})

    def test_repeated_recording_is_idempotent(self):
        path = review.CATALOGS / 'cancellation_policies.json'
        before = path.read_bytes()
        review.main()
        review.main()
        self.assertEqual(path.read_bytes(), before)


class December5VenueHttpTests(IsolatedAppHttpCase):
    def test_two_new_policy_sources_render_without_changing_booking(self):
        baseline = {r['id']: r for r in review.get_catalog()['courts']}
        for ident in [review.SUNLIFE, review.CHOFU]:
            row = baseline[ident]
            with self.subTest(ident=ident):
                status, body, _ = self.request('/venues?' + urlencode({'v_q': row['name']}))
                self.assertEqual(status, 200)
                text = body.decode()
                self.assertIn(row['cancellation']['source_url'], text)
                self.assertIn(review.CHECKED, text)
                self.assertIn('営利', text)

    def test_bounded_public_api_preserves_tariffs_units_and_booking(self):
        baseline = {r['id']: r for r in review.get_catalog()['courts']}
        for ident in [review.SUNLIFE, review.CHOFU]:
            old = baseline[ident]
            status, body, _ = self.request('/api/venues?' + urlencode({'view': 'page', 'v_q': old['name'], 'limit': 5}))
            self.assertEqual(status, 200)
            rows = json.loads(body)['courts']
            self.assertLessEqual(len(rows), 5)
            row = next(r for r in rows if r['id'] == ident)
            self.assertEqual(row['booking_url'], old['booking_url'])
            self.assertEqual(row['fee_options'], old['fee_options'])
            self.assertEqual(row['cancellation'], old['cancellation'])


if __name__ == '__main__':
    unittest.main()
