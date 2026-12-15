"""Keep original tariffs while checking indoor refund and restriction boundaries."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261206 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold, assert_fee_history


class December6VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}

    def test_scope_unknowns_and_closed_field_are_preserved(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 26)
        self.assertEqual(len(review.PRICED_RECHECKS), 18)
        self.assertEqual(len(review.TARIFF_HOLDS), 8)
        self.assertEqual(len(self.rows), 1206)
        unknown = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unknown) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unknown + later), 70)
        self.assertEqual(self.rows[review.REVIEWED_IDS[0]]['availability_status'], 'SUSPENDED')
        for ident in review.REVIEWED_IDS[20:]:
            assert_historical_hold(self, self.rows[ident])

    def test_koto_indoor_not_outdoor_refunds_and_unpaid_obligations(self):
        for ident in review.KOTO:
            policy = self.rows[ident]['cancellation']
            self.assertEqual(policy['source_url'], review.KOTO_SOURCE)
            for text in ['利用承認時点で支払義務', '申請当日の取消は請求なし', '利用当日の申請は取消不可',
                         '15日前', '5割還付', '14日前から当日は還付なし', '災害', '全額還付',
                         '屋外の3日前・2日前', '屋内へ転用しません', '窓口現金', '相殺', '直前営業日',
                         '未引落しの予約でも支払義務なしとは扱いません']:
                self.assertIn(text, policy['summary'])

    def test_chiyoda_keeps_business_days_literal_and_no_subletting(self):
        policy = self.rows[review.CHIYODA]['cancellation']
        self.assertEqual(policy['source_url'], review.CHIYODA_SOURCE)
        for text in ['3営業日以内の20時', '予約日の10営業日前、20時まで', '承認書', '半額返金',
                     '暦日へ読み替えず', '未確認', '譲渡・転貸は禁止', '団体登録者以外']:
            self.assertIn(text, policy['summary'])

    def test_kunitachi_own_gym_refund_not_park_and_strict_city_members(self):
        policy = self.rows[review.KUNITACHI]['cancellation']
        self.assertEqual(policy['source_url'], review.KUNITACHI_SOURCE)
        for text in ['30日前', '全額還付', '15日前', '半額還付', '来館', '利用者カード',
                     '本人以外', '15日前より後の還付率', '確認できず', '10名以上', '市外の方が1名']:
            self.assertIn(text, policy['summary'])

    def test_machida_points_are_not_cash_fees_or_automatic_rain_refunds(self):
        policy = self.rows[review.MACHIDA]['cancellation']
        self.assertEqual(policy['source_url'], review.MACHIDA_SOURCE)
        for text in ['前日まで', '開始時刻前', '3週間前', '1pt', '2pt', '60分未満',
                     '翌々月', '2週間前', '施設側', '自己判断', '金銭の取消料・還付率', '未確認']:
            self.assertIn(text, policy['summary'])

    def test_original_catalogs_tariffs_contacts_and_policy_prefix_survive(self):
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
        self.assertEqual(len(review.reviewed_policies()), 7)
        self.assertFalse({r['id'] for r in old} & {r['id'] for r in review.reviewed_policies()})

    def test_recording_is_idempotent(self):
        path = review.CATALOGS / 'cancellation_policies.json'
        before = path.read_bytes()
        review.main()
        review.main()
        self.assertEqual(path.read_bytes(), before)


class December6VenueHttpTests(IsolatedAppHttpCase):
    def test_all_seven_policies_render_with_exact_sources_and_date(self):
        rows = {r['id']: r for r in review.get_catalog()['courts']}
        for policy in review.reviewed_policies():
            with self.subTest(ident=policy['id']):
                status, body, _ = self.request('/venues?' + urlencode({'v_q': rows[policy['id']]['name'], 'v_show_suspended': '1'}))
                self.assertEqual(status, 200)
                self.assertIn(policy['source_url'], body.decode())
                self.assertIn(review.CHECKED, body.decode())

    def test_bounded_api_keeps_original_prices_and_booking_urls(self):
        rows = {r['id']: r for r in review.get_catalog()['courts']}
        for policy in review.reviewed_policies():
            old = rows[policy['id']]
            status, body, _ = self.request('/api/venues?' + urlencode({'view': 'page', 'v_q': old['name'], 'limit': 5, 'v_show_suspended': '1'}))
            self.assertEqual(status, 200)
            data = json.loads(body)['courts']
            self.assertLessEqual(len(data), 5)
            row = next(r for r in data if r['id'] == policy['id'])
            self.assertEqual(row['booking_url'], old['booking_url'])
            self.assertEqual(row['fee_options'], old['fee_options'])
            self.assertEqual(row['cancellation'], policy)


if __name__ == '__main__':
    unittest.main()
