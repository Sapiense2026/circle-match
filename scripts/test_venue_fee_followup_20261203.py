"""Keep a scoped new indoor policy separate from old tariffs and unrelated venues."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261203 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold, assert_fee_history


class December3VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}
        cls.policy = review.reviewed_policies()[0]

    def test_reviewed_coverage_and_unknown_prices_remain_distinct(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 26)
        self.assertEqual(len(review.PRICED_RECHECKS), 15)
        self.assertEqual(len(review.HOLDS), 11)
        self.assertEqual(len(self.rows), 1206)
        unpriced = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unpriced) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unpriced + later), 70)
        for ident in review.HOLDS:
            assert_historical_hold(self, self.rows[ident])

    def test_kirigaoka_policy_exact_source_and_identity(self):
        policy = self.rows[review.KIRIGAOKA]['cancellation']
        self.assertEqual(policy, self.policy)
        self.assertEqual(policy['checked_at'], review.CHECKED)
        self.assertEqual(policy['source_url'], review.KITA_GUIDE)
        for phrase in ['支払前は予約システム', '支払後は体育系窓口', '電話取消不可', '公的証明書',
                       'オンライン決済の場合は領収書不要', '団体登録メンバーのみ', '委任状があっても不可',
                       '14日前', '全額還付', '未払いなら取消手続き終了', '13～7日前', '半額還付',
                       '6日前～当日', '全額納付', '屋内施設一覧に桐ケ丘体育館', '雨天返金は確認していません']:
            self.assertIn(phrase, policy['summary'])

    def test_existing_catalogs_tariffs_contacts_and_history_are_unchanged(self):
        for name in ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json', 'fee_plans.json']:
            path = 'outputs/venues/catalogs/' + name
            old = subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT)
            current = (review.ROOT / path).read_text(encoding='utf-8')
            if name == 'fee_plans.json':
                assert_fee_history(self, json.loads(current), json.loads(old), review.CHECKED)
            else:
                self.assertEqual(current, old.decode('utf-8'))
        path = 'outputs/circle_public_contacts.json'
        old = subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT)
        self.assertEqual(len(json.loads(old)), 496)
        self.assertEqual((review.ROOT / path).read_text(encoding='utf-8'), old.decode('utf-8'))
        path = 'outputs/venues/catalogs/cancellation_policies.json'
        old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
        now = json.loads((review.ROOT / path).read_bytes())
        self.assertEqual(now[:len(old) + 1], old + [self.policy])
        self.assertFalse(any(r['id'] == review.KIRIGAOKA for r in old))

    def test_repeated_recording_is_idempotent(self):
        path = review.CATALOGS / 'cancellation_policies.json'
        before = path.read_bytes()
        review.main()
        review.main()
        self.assertEqual(path.read_bytes(), before)


class December3VenueHttpTests(IsolatedAppHttpCase):
    def test_new_policy_is_visible_in_server_rendered_page(self):
        status, body, _ = self.request('/venues?' + urlencode({'v_q': '桐ケ丘体育館'}))
        self.assertEqual(status, 200)
        text = body.decode()
        for phrase in ['14日前', '13～7日前', '電話取消不可', '団体登録メンバーのみ', review.CHECKED]:
            self.assertIn(phrase, text)
        self.assertIn(review.KITA_GUIDE, text)

    def test_public_api_keeps_original_booking_link_and_existing_tariffs(self):
        status, body, _ = self.request('/api/venues?' + urlencode({'q': '桐ケ丘体育館', 'limit': 5}))
        self.assertEqual(status, 200)
        row = next(r for r in json.loads(body)['courts'] if r['id'] == review.KIRIGAOKA)
        original = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':outputs/venues/catalogs/fee_plans.json'], cwd=review.ROOT))
        tariff = next(r for r in original if r['id'] == review.KIRIGAOKA)
        self.assertEqual(row['fee_options'], tariff['fee_options'])
        self.assertEqual(row['fee_checked_at'], tariff['checked_at'])
        self.assertEqual(row['cancellation']['summary'], review.reviewed_policies()[0]['summary'])
        self.assertTrue(row['booking_url'].startswith('https://spopita.jp/'))
