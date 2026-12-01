"""Keep conditional fees, conflicting policies and legacy coverage distinct."""
import json
import subprocess
import unittest
from urllib.parse import urlencode

import record_venue_fee_review_20261201 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices


class December1VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}
        cls.fees = {r['id']: r for r in review.reviewed_fees()}
        cls.policies = {r['id']: r['summary'] for r in review.reviewed_policies()}

    def ranges(self, ident):
        return {r['unit']: (r['minimum'], r['maximum']) for r in self.rows[ident]['fee_ranges']}

    def test_coverage_counts_are_not_newly_priced(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 27)
        self.assertEqual(len(self.fees), 17)
        self.assertEqual(len(self.policies), 15)
        self.assertEqual(len(self.rows), 1206)
        unpriced = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unpriced) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unpriced + later), 70)
        for ident in self.fees:
            self.assertIsNotNone(self.rows[ident]['price_from'])
        for ident in review.HOLDS:
            self.assertFalse(review.has_price(self.rows[ident]))
        for row in review.reviewed_fees() + review.reviewed_policies():
            self.assertEqual(row['checked_at'], '2026-12-01')

    def test_fuchu_residency_and_lighting_not_one_unconditional_range(self):
        for ident, _, lighting in review.FUCHU_COURTS:
            self.assertEqual(self.ranges(ident), {
                '市内登録・庭球場1面1時間': (400, 400),
                '市外個人登録・庭球場1面1時間': (800, 800)})
            note = self.rows[ident]['fee_note']
            for text in ['市内在勤・在学でも市外区分', '高校生相当', 'クラブ登録は市内のみ', '10名以上', '照明']:
                self.assertIn(text, note)
            self.assertEqual('650円' in note, lighting)
            if lighting:
                self.assertIn('1,300円', note)
                self.assertIn('施設使用料には含めていません', note)

    def test_nerima_area_duration_and_seasons(self):
        self.assertEqual(self.ranges('tokyo-sports-030'), {
            '陸上競技場全面・3時間': (9000, 9000), '陸上競技場全面・2時間': (6000, 6000),
            '陸上競技場半面・3時間': (4500, 4500), '陸上競技場半面・2時間': (3000, 3000)})
        for text in ['6～7月', '10～3月', '人工芝部分のみ', '一般開放の無料料金は混ぜません', '10名以上', '過半数']:
            self.assertIn(text, self.rows['tokyo-sports-030']['fee_note'])

    def test_akabane_three_hours_separate_area_and_lighting(self):
        self.assertEqual(self.ranges('tokyo-sports-034'), {
            'グランド全面・3時間': (10840, 14900), 'グランド半面・3時間': (5420, 7450)})
        self.assertEqual(len(self.fees['tokyo-sports-034']['fee_options']), 10)
        for text in ['4～10月のみ', '4,620円', '2,310円', '全日9～21時の割引料金']:
            self.assertIn(text, self.rows['tokyo-sports-034']['fee_note'])
        self.assertEqual(self.rows['tokyo-sports-034']['cancellation']['checked_at'], '2026-11-23')

    def test_kasai_free_requires_team_eligibility_and_igusa_area(self):
        self.assertEqual(self.ranges('tokyo-sports-041'), {
            '一般・フィールド貸切1時間': (1720, 1720), '小中学生チーム・フィールド貸切1時間': (0, 0)})
        for text in ['2026年4月1日', '個人には適用不可', '別途1時間1,050円', '抽選可否・受付時期']:
            self.assertIn(text, self.rows['tokyo-sports-041']['fee_note'])
        self.assertEqual(self.rows['tokyo-sports-041']['cancellation']['checked_at'], '2026-11-23')
        self.assertEqual(self.ranges('tokyo-sports-043'), {
            '天然芝運動場全面・2時間': (9400, 9400), '天然芝運動場半面・2時間': (4700, 4700)})
        self.assertEqual(self.rows['tokyo-sports-043']['cancellation']['checked_at'], '2026-11-24')

    def test_fuchu_refund_procedure_and_exceptions(self):
        for ident, _, _ in review.FUCHU_COURTS:
            for text in ['前月同日まで100%', '10日前まで50%', '9日前以降0%', '12月28日',
                         '委任状', '予約誤りでも同じ率', '50円単位', '雨天', '一律に適用しません']:
                self.assertIn(text, self.policies[ident])
        self.assertNotIn('fuchu-koyanagi', self.policies)
        self.assertNotIn('fuchu-koyanagi', self.fees)

    def test_conflicting_nerima_guides_and_current_toshima_rule(self):
        note = self.policies['tokyo-sports-030']
        for text in ['記載差', '7日前', '翌月1日', '各月1枠', '30日間', '90日間',
                     '適用確認が必要', '必ず施設に連絡・協議', '金銭的取消料・還付率は未確認']:
            self.assertIn(text, note)
        note = self.policies['tokyo-venue-a74e54348f42']
        for text in ['既納使用料を還付せず', '利用枠移動不可', '2週間前', '現行の期限として断定しません', '例外は未確認']:
            self.assertIn(text, note)

    def test_original_data_prior_reviews_contacts_and_idempotence(self):
        names = ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json', 'fee_plans.json', 'cancellation_policies.json']
        before = [(review.CATALOGS / name).read_bytes() for name in names]
        for name, raw in zip(names, before):
            old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':outputs/venues/catalogs/' + name], cwd=review.ROOT))
            current = json.loads(raw)
            if name.startswith('tokyo_'):
                self.assertEqual(current, old)
            else:
                additions = review.reviewed_fees() if name == 'fee_plans.json' else review.reviewed_policies()
                self.assertEqual(current[:len(old) + len(additions)], old + additions)
        path = 'outputs/circle_public_contacts.json'
        prior = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
        self.assertEqual(len(prior), 496)
        self.assertEqual(json.loads((review.ROOT / path).read_bytes())[:496], prior)
        review.main()
        self.assertEqual(before, [(review.CATALOGS / name).read_bytes() for name in names])


class December1VenuePublicTests(IsolatedAppHttpCase):
    def test_public_tariffs_registration_and_conflicting_policy_visible(self):
        names = ['tokyo-sports-030', 'tokyo-sports-034', 'tokyo-sports-041', 'fuchu-heiwa-mori']
        phrases = [
            ('9,000円', '半面・2時間', '記載差', '90日間'),
            ('10,840円', '14,900円', '3時間', '4,620円'),
            ('1,720円', '無料', '小・中学生チーム', '1,050円'),
            ('400円', '800円', '市内在勤・在学でも市外区分', '1,300円', '100%')]
        rows = {r['id']: r for r in review.get_catalog()['courts']}
        for ident, expected in zip(names, phrases):
            with self.subTest(venue=ident):
                status, body, _ = self.request('/venues?' + urlencode({'v_q': rows[ident]['name']}))
                self.assertEqual(status, 200)
                for text in expected:
                    self.assertIn(text, body.decode())
