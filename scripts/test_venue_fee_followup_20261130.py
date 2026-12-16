"""Legacy refinement must preserve area, duration, eligibility and first-coverage counts."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261130 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold


class November30VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']:r for r in review.get_catalog()['courts']}
        cls.fees = {r['id']:r for r in review.reviewed_fees()}
        cls.policies = {r['id']:r['summary'] for r in review.reviewed_policies()}

    def ranges(self, ident):
        return {r['unit']:(r['minimum'],r['maximum']) for r in self.rows[ident]['fee_ranges']}

    def test_coverage_first_prices_and_holds(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)),26)
        self.assertEqual(len(self.fees),18)
        self.assertEqual(len(self.policies),7)
        self.assertEqual(len(self.rows),1206)
        unpriced = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(),review.CHECKED)
        self.assertEqual(len(unpriced)+len(later),81)
        self.assertEqual(sum(r['availability_status']!='SUSPENDED' for r in unpriced+later),70)
        for ident in review.HOLDS:
            assert_historical_hold(self, self.rows[ident])
        self.assertIsNone(self.rows[review.NEW[0]]['price_from'])
        for ident in review.LEGACY:
            self.assertIsNotNone(self.rows[ident]['price_from'])

    def test_fuchu_duration_and_rooms_are_not_merged(self):
        self.assertEqual(self.ranges('tokyo-sports-028'),{
            '市内団体・第1体育室全面・3時間':(8600,12000),
            '市内団体・第1体育室全面・2時間15分':(6700,6700),
            '市内団体・第2体育室全面・3時間':(4500,6000),
            '市内団体・第2体育室全面・2時間15分':(3500,3500)})

    def test_itabashi_half_full_and_three_four_hours(self):
        for ident,_,_,amounts,_ in review.ITABASHI:
            self.assertEqual(self.ranges(ident),{
                '競技場半面・3時間':(min(amounts[0],amounts[4]),max(amounts[0],amounts[4])),
                '競技場全面・3時間':(min(amounts[1],amounts[5]),max(amounts[1],amounts[5])),
                '競技場半面・4時間':(amounts[2],amounts[2]),'競技場全面・4時間':(amounts[3],amounts[3])})
            self.assertIn('転貸不可',self.rows[ident]['fee_note'])

    def test_shinjuku_lighting_and_tama_partial_closure(self):
        self.assertEqual(self.ranges('tokyo-venue-350a0d256f7b'),{
            '大体育室全面・3時間':(34700,34700),'大体育室全面・3時間30分':(40500,40500),
            '大体育室全面・2時間30分':(40500,40500),'小体育室・3時間':(11700,11700),
            '小体育室・3時間30分':(13600,13600),'小体育室・2時間30分':(11200,11200)})
        self.assertIn('午前6,600円・午後7,700円',self.rows['tokyo-venue-350a0d256f7b']['fee_note'])
        self.assertEqual(self.ranges('tokyo-gym-d0919cca3c1d'),{'市内団体・第1ホール全面・2時間45分':(9340,10660)})
        row=self.rows['tokyo-gym-d0919cca3c1d']
        self.assertNotEqual(row['availability_status'],'SUSPENDED')
        self.assertTrue(all('第2' not in r['label'] for r in row['fee_options']))
        for text in ['倍額','最高入場料×100','第2ホール','使用不可','全体の休館とは扱いません']:
            self.assertIn(text,row['fee_note'])

    def test_per_person_is_not_court_hire_and_yunan_calendar_is_qualified(self):
        self.assertEqual(self.ranges('public-hpsc-outdoor'),{'ビジター1人1回':(950,950)})
        self.assertIn('貸切料金ではありません',self.rows['public-hpsc-outdoor']['fee_note'])
        row=self.rows[review.NEW[0]]
        self.assertEqual(self.ranges(review.NEW[0]),{'WEB・1面6名まで・60分':(2400,4900),'WEB・1面6名まで・30分':(2450,2450)})
        for text in ['表示週','全日程の固定料金','追加1人1時間400円','電話予約','即時確定とは扱いません']:
            self.assertIn(text,row['fee_note'])
        self.assertEqual(row['cancellation']['checked_at'],'2026-11-22')

    def test_tennis_seasons_and_same_duration_ranges(self):
        self.assertEqual(self.ranges('katsushika-mizumoto'),{'庭球場1面・2時間':(1200,2300)})
        self.assertEqual(self.ranges('adachi-sogo'),{'庭球場1面・1時間':(600,800)})
        self.assertIn('12～2月には適用しません',self.rows['adachi-sogo']['fee_note'])
        self.assertIn('12～3月',self.rows['kita-kirigaoka']['fee_note'])
        for ident in ['suginami-kamiigusa','suginami-myoushoji']:
            self.assertEqual(self.ranges(ident),{'庭球場1面・2時間':(1500,1500)})

    def test_cancellation_rates_and_no_automatic_fee_invention(self):
        for phrase in ['1か月前の同日','14日前','半額','窓口']:
            self.assertIn(phrase,self.policies['tokyo-venue-350a0d256f7b'])
        for phrase in ['80%','50%','2日前以降','現金還付','利用日まで','屋内体育館の当然の免除とはしません']:
            self.assertIn(phrase,self.policies['tokyo-gym-d0919cca3c1d'])
        for ident in ['kita-kirigaoka','kita-takinogawa']:
            for phrase in ['14日前','13～7日前','未払い','全額支払','電話不可']:
                self.assertIn(phrase,self.policies[ident])
        for ident in ['suginami-kamiigusa','suginami-myoushoji']:
            for phrase in ['翌日から30日間','翌日から90日間','自動徴収される取消料ではありません']:
                self.assertIn(phrase,self.policies[ident])
        self.assertIn('2026年12月4日',self.policies['adachi-sogo'])
        self.assertIn('施行前',self.policies['adachi-sogo'])

    def test_original_catalogs_contacts_prior_reviews_and_idempotence(self):
        names=['tokyo_tennis.json','tokyo_sports.json','tokyo_expansion.json','fee_plans.json','cancellation_policies.json']
        before=[(review.CATALOGS/name).read_bytes() for name in names]
        for name,raw in zip(names,before):
            old=json.loads(subprocess.check_output(['git','show',review.BASE+':outputs/venues/catalogs/'+name],cwd=review.ROOT))
            current=json.loads(raw)
            if name.startswith('tokyo_'):
                self.assertEqual(current,old)
            else:
                additions=review.reviewed_fees() if name=='fee_plans.json' else review.reviewed_policies()
                expected=old+additions
                self.assertEqual(current[:len(expected)],expected)
        path='outputs/circle_public_contacts.json'
        prior=json.loads(subprocess.check_output(['git','show',review.BASE+':'+path],cwd=review.ROOT))
        self.assertEqual(len(prior),496)
        self.assertEqual(json.loads((review.ROOT/path).read_bytes())[:496],prior)
        review.main()
        self.assertEqual(before,[(review.CATALOGS/name).read_bytes() for name in names])


class November30VenuePublicTests(IsolatedAppHttpCase):
    def test_public_source_units_and_notices(self):
        for name,phrases in [
            ('田無ユーナンスポーツプラザ',('2,400円','4,900円','2,450円','60分','30分','6名まで')),
            ('新宿スポーツセンター',('34,700円','3時間30分','7,700円','1か月前の同日')),
            ('上板橋体育館',('8,250円','27,700円','競技場半面・3時間','競技場全面・4時間')),
            ('多摩市立総合体育館',('9,340円','10,660円','2時間45分','第2ホール','80%')),
        ]:
            with self.subTest(venue=name):
                status,body,_=self.request('/venues?'+urlencode({'v_q':name}))
                self.assertEqual(status,200)
                for text in phrases:
                    self.assertIn(text,body.decode())
