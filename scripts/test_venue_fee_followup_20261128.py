"""Exact gym durations and weather/booking restrictions must not become invented fees."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261128 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold


class November28VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}
        cls.policies = {r['id']: r['summary'] for r in review.reviewed_policies()}

    def test_coverage_counts_detailed_tariffs_and_holds(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 26)
        self.assertEqual(len(review.RECHECKS), 20)
        self.assertEqual(len(review.HOLDS), 6)
        self.assertEqual(len(review.reviewed_fees()), 2)
        self.assertEqual(len(self.policies), 12)
        self.assertEqual(len(self.rows), 1206)
        unpriced = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unpriced) + len(later), 82)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unpriced + later), 71)
        for ident in review.HOLDS:
            assert_historical_hold(self, self.rows[ident])

    def test_full_gym_tariffs_keep_three_and_two_half_hours_separate(self):
        for ident, expected in [
            (review.BUNKYO_IDS[0], {'競技場全面3時間': (27800,37200), '競技場全面2時間30分': (27800,27800)}),
            (review.BUNKYO_IDS[1], {'競技場全面3時間': (20800,24100), '競技場全面2時間30分': (17800,17800)}),
        ]:
            row = self.rows[ident]
            self.assertEqual({r['unit']:(r['minimum'],r['maximum']) for r in row['fee_ranges']}, expected)
            self.assertEqual(row['fee_checked_at'], review.CHECKED)
            self.assertEqual(len(row['fee_options']), 4)
            for text in ['全面', '分割面', '個人入場料', '付帯設備', '換算せず']:
                self.assertIn(text, row['fee_note'])

    def test_legacy_price_detail_does_not_change_historical_coverage(self):
        legacy = {'id':'known','price_from':100,'fee_options':[{}],'fee_checked_at':'2026-11-28'}
        new = {'id':'new','price_from':None,'fee_options':[{}],'fee_checked_at':'2026-11-28'}
        old = dict(new,id='older',fee_checked_at='2026-10-01')
        self.assertEqual(later_first_prices([legacy,new,old], '2026-11-24'), [new])
        for ident in review.BUNKYO_IDS:
            self.assertNotIn(self.rows[ident], later_first_prices(self.rows.values(), '2026-11-24'))

    def test_weather_refunds_are_scoped_to_indoor_facility_closure(self):
        for ident in review.BUNKYO_IDS:
            for phrase in ['特別警戒アラート', '全額還付', '臨時閉館', '屋内体育館へ流用しません', '自己都合']:
                self.assertIn(phrase, self.policies[ident])
        for ident in review.MEGURO_IDS:
            for phrase in ['5日前', '直前取消3回', '同じ時間帯', '還付手続き', '3日前', '屋内に適用しません']:
                self.assertIn(phrase, self.policies[ident])

    def test_system_restrictions_start_after_use_day_not_cancellation_day(self):
        for ident in review.NERIMA_IDS:
            text = self.policies[ident]
            for phrase in ['7日前', '6日前', '利用予定日の翌日から30日間', '翌日から90日間',
                           '既に予約済み', '窓口', '抽選申込は不可', '自動徴収される取消料金ではありません', '悪天候']:
                self.assertIn(phrase, text)
        self.assertNotIn('private-ivy-hachioji', self.policies)
        self.assertNotIn('tokyo-sports-025', self.policies)

    def test_prior_catalogs_contacts_reviews_and_idempotence(self):
        names = ['tokyo_tennis.json','tokyo_sports.json','tokyo_expansion.json','fee_plans.json','cancellation_policies.json']
        before = [(review.CATALOGS / name).read_bytes() for name in names]
        for name, raw in zip(names,before):
            old = subprocess.check_output(['git','show',review.BASE+':outputs/venues/catalogs/'+name],cwd=review.ROOT)
            if name.startswith('tokyo_'):
                self.assertEqual(raw.replace(b'\r\n',b'\n'), old.replace(b'\r\n',b'\n'))
            else:
                additions = review.reviewed_fees() if name=='fee_plans.json' else review.reviewed_policies()
                expected = json.loads(old)+additions
                self.assertEqual(json.loads(raw)[:len(expected)], expected)
        path = 'outputs/circle_public_contacts.json'
        prior = subprocess.check_output(['git','show',review.BASE+':'+path],cwd=review.ROOT)
        self.assertEqual(json.loads((review.ROOT/path).read_bytes())[:len(json.loads(prior))], json.loads(prior))
        review.main()
        self.assertEqual(before, [(review.CATALOGS/name).read_bytes() for name in names])


class November28VenuePublicTests(IsolatedAppHttpCase):
    def test_public_tariff_units_and_cancellation_scopes(self):
        for name, phrases in [
            ('文京スポーツセンター', ('27,800円','37,200円','競技場全面3時間','特別警戒アラート')),
            ('文京総合体育館', ('17,800円','24,100円','競技場全面2時間30分')),
            ('八雲体育館', ('直前取消3回','同じ時間帯','還付手続き')),
            ('平和台体育館', ('利用予定日の翌日から30日間','翌日から90日間','自動徴収される取消料金ではありません')),
        ]:
            with self.subTest(venue=name):
                status, body, _ = self.request('/venues?'+urlencode({'v_q':name}))
                self.assertEqual(status,200)
                for text in phrases:
                    self.assertIn(text, body.decode())
