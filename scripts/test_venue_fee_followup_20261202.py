"""Preserve exact identities while qualifying outdoor prices and refund eligibility."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261202 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices


class December2VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}
        cls.fees = {r['id']: r for r in review.reviewed_fees()}
        cls.policies = {r['id']: r['summary'] for r in review.reviewed_policies()}

    def ranges(self, ident):
        return {r['unit']: (r['minimum'], r['maximum']) for r in self.rows[ident]['fee_ranges']}

    def test_refinements_do_not_claim_new_price_coverage(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 26)
        self.assertEqual(len(self.fees), 17)
        self.assertEqual(len(self.policies), 16)
        self.assertEqual(len(self.rows), 1206)
        unpriced = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unpriced) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unpriced + later), 70)
        for ident in self.fees:
            self.assertIsNotNone(self.rows[ident]['price_from'])
        for ident in review.HOLDS:
            self.assertFalse(review.has_price(self.rows[ident]))

    def test_oizumi_field_areas_and_extra_lighting(self):
        self.assertEqual(self.ranges(review.OIZUMI), {
            '多目的運動場全面・2時間': (4400, 4400), '多目的運動場半面・2時間': (2200, 2200)})
        for text in ['全面2,200円', '半面1,100円', '庭球場', '個人無料開放', '照明時間中の個人開放なし']:
            self.assertIn(text, self.rows[review.OIZUMI]['fee_note'])
        self.assertEqual(self.rows[review.OIZUMI]['cancellation']['checked_at'], '2026-11-28')

    def test_hachioji_own_source_and_two_hour_unit(self):
        for ident, page, amount in review.HACHIOJI:
            self.assertEqual(self.ranges(ident), {'テニスコート・2時間': (amount, amount)})
            self.assertTrue(self.fees[ident]['fee_options'][0]['source_url'].endswith(page + '.html'))
            for text in ['16歳以上', '抽選不可', '当日現地', '市外割増', '推測して設定しません']:
                self.assertIn(text, self.rows[ident]['fee_note'])
        self.assertIn('1回1,000円', self.rows['hachioji-fujimori']['fee_note'])
        self.assertNotIn('1時間1,000円', self.rows['hachioji-fujimori']['fee_note'])

    def test_tama_city_and_outside_rates_and_narahara_exception(self):
        for ident in review.TAMA:
            amount = 730 if ident == 'tama-ichinomiya' else 1030
            expected = {'市内個人登録・庭球場1面2時間': (amount, amount)}
            if ident != 'tama-narahara':
                expected['市外個人登録・庭球場1面2時間'] = (amount * 2, amount * 2)
            self.assertEqual(self.ranges(ident), expected)
            for text in ['市内在住・在勤・在学', '中学校卒業以上', '令和2年4月1日版', '減額免除の対象外']:
                self.assertIn(text, self.rows[ident]['fee_note'])
        note = self.rows['tama-narahara']['fee_note']
        self.assertIn('市外登録者利用不可', note)
        self.assertIn('利用可能な料金として掲載しません', note)
        self.assertTrue(all(r['amount'] != 2060 for r in self.fees['tama-narahara']['fee_options']))

    def test_tama_lighting_and_ballfield_not_tennis(self):
        for ident in ['tama-ipponsugi', 'tama-renkoji']:
            note = self.rows[ident]['fee_note']
            for text in ['別途1時間以内', '520円', '1,040円', '月別開放表']:
                self.assertIn(text, note)
        self.assertIn('球技場料金ではありません', self.rows['tama-ichinomiya']['fee_note'])

    def test_hachioji_penalty_timing_is_not_a_cash_fee(self):
        for ident, _, _ in review.HACHIOJI:
            for text in ['前日までは施設予約システム', '当日は施設へ直接電話', '翌々月1日から3か月間',
                         '7月1日～9月30日', '予約は有効', '自動徴収の取消料とは扱いません', '雨天時', '未確認']:
                self.assertIn(text, self.policies[ident])

    def test_tama_refund_rates_weather_duration_and_required_documents(self):
        for ident in review.TAMA:
            for text in ['前月1～15日まで80%', '3日前まで50%', '2日前以降', '5年以内に100%',
                         '30分以上利用した場合は還付不可', '7日前まで', '1回限り', '紙の承認書兼明細書',
                         '窓口現金還付', '利用日まで', '再発行不可', 'コイン受取確認書類', '自動返金とは扱いません']:
                self.assertIn(text, self.policies[ident])

    def test_prior_catalogs_contacts_gym_reviews_and_idempotence(self):
        names = ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json', 'fee_plans.json', 'cancellation_policies.json']
        before = [(review.CATALOGS / name).read_bytes() for name in names]
        for name, raw in zip(names, before):
            old = json.loads(subprocess.check_output(['git','show',review.BASE + ':outputs/venues/catalogs/' + name], cwd=review.ROOT))
            current = json.loads(raw)
            if name.startswith('tokyo_'):
                self.assertEqual(current, old)
            else:
                additions = review.reviewed_fees() if name == 'fee_plans.json' else review.reviewed_policies()
                self.assertEqual(current[:len(old) + len(additions)], old + additions)
        for ident in review.NERIMA_GYMS:
            self.assertNotIn(ident, self.fees)
            self.assertNotIn(ident, self.policies)
            self.assertEqual(self.rows[ident]['fee_checked_at'], '2026-10-12')
        path = 'outputs/circle_public_contacts.json'
        prior = json.loads(subprocess.check_output(['git','show',review.BASE + ':' + path], cwd=review.ROOT))
        self.assertEqual(len(prior), 496)
        self.assertEqual(json.loads((review.ROOT / path).read_bytes())[:496], prior)
        review.main()
        self.assertEqual(before, [(review.CATALOGS / name).read_bytes() for name in names])


class December2VenuePublicTests(IsolatedAppHttpCase):
    def test_public_sources_units_registration_and_refunds(self):
        rows = {r['id']: r for r in review.get_catalog()['courts']}
        for ident, phrases in [
            (review.OIZUMI, ['4,400円', '2,200円', '多目的運動場全面・2時間', '照明']),
            ('hachioji-fujimori', ['1,500円', '1回1,000円', '翌々月1日から3か月間']),
            ('tama-narahara', ['1,030円', '市外登録者利用不可', '30分以上', '窓口現金還付']),
            ('tama-ichinomiya', ['730円', '1,460円', '球技場料金ではありません']),
        ]:
            with self.subTest(venue=ident):
                status, body, _ = self.request('/venues?' + urlencode({'v_q': rows[ident]['name']}))
                self.assertEqual(status, 200)
                for text in phrases:
                    self.assertIn(text, body.decode())
