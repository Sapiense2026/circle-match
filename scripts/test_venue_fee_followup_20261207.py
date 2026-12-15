"""Verify scoped refunds and append-only identity preservation for a closed gym."""
import json
import subprocess
import unittest
from urllib.parse import urlencode
from unittest.mock import patch

import record_venue_fee_review_20261207 as review
from test_venues import IsolatedAppHttpCase
from venue_review_test_helpers import later_first_prices, assert_historical_hold, assert_fee_history


class December7VenueReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {r['id']: r for r in review.get_catalog()['courts']}

    def test_scope_and_unknowns_are_preserved(self):
        self.assertEqual(len(set(review.REVIEWED_IDS)), 27)
        self.assertEqual(len(review.PRICED_RECHECKS), 17)
        self.assertEqual(len(self.rows), 1206)
        unknown = [r for r in self.rows.values() if not review.has_price(r)]
        later = later_first_prices(self.rows.values(), review.CHECKED)
        self.assertEqual(len(unknown) + len(later), 81)
        self.assertEqual(sum(r['availability_status'] != 'SUSPENDED' for r in unknown + later), 70)
        for ident in review.HOLDS:
            assert_historical_hold(self, self.rows[ident])

    def test_koto_keeps_indoor_boundaries_and_unpaid_obligation(self):
        policy = self.rows[review.KOTO]['cancellation']
        self.assertEqual(policy['source_url'], review.KOTO_SOURCE)
        for text in ['支払義務', '申請当日の取消は請求なし', '利用当日の申請は取消不可',
                     '15日前', '5割還付', '14日前', '屋内へ転用しません', '直前営業日', '再振替請求分とは相殺されません']:
            self.assertIn(text, policy['summary'])

    def test_tsukiji_general_group_not_every_registration_or_hall(self):
        policy = self.rows[review.TSUKIJI]['cancellation']
        self.assertEqual(policy['source_url'], review.TSUKIJI_SOURCE)
        for text in ['2025年3月15日', '一般登録団体', '返金不可', '一律適用しません',
                     '取消締切', '天候免除', '未確認', '2名以上', '転貸', 'ホール全体利用の例外']:
            self.assertIn(text, policy['summary'])

    def test_closed_gym_is_retained_with_dated_official_evidence(self):
        row = self.rows[review.CLOSED]
        self.assertEqual(row['availability_status'], 'SUSPENDED')
        self.assertEqual(row['availability_note'], review.CLOSURE_NOTE)
        self.assertEqual(row['availability_checked_at'], review.CHECKED)
        self.assertIn(review.CLOSURE_EVIDENCE, row['sources'])
        self.assertIn('2028年4月（予定）', row['availability_note'])
        self.assertTrue(review.has_price(row))

    def test_only_approved_closure_changes_original_catalogs(self):
        for path in ['tokyo_tennis.json', 'tokyo_sports.json', 'tokyo_expansion.json', 'fee_plans.json']:
            full = 'outputs/venues/catalogs/' + path
            old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + full], cwd=review.ROOT))
            now = json.loads((review.ROOT / full).read_bytes())
            if path == 'fee_plans.json':
                assert_fee_history(self, now, old, review.CHECKED)
            else:
                self.assertEqual(now, old)
        path = 'outputs/circle_public_contacts.json'
        self.assertEqual((review.ROOT / path).read_text(encoding='utf-8'),
            subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT).decode())
        path = 'outputs/venues/catalogs/cancellation_policies.json'
        old = json.loads(subprocess.check_output(['git', 'show', review.BASE + ':' + path], cwd=review.ROOT))
        expected = old + review.reviewed_policies()
        now = json.loads((review.ROOT / path).read_bytes())
        self.assertEqual(now[:len(expected)], expected)
        self.assertTrue(all(r['checked_at'] > review.CHECKED for r in now[len(expected):]))

    def test_repeated_recording_does_not_change_history(self):
        paths = [review.CATALOGS / p for p in ['tokyo_expansion.json', 'closure_reviews.json', 'cancellation_policies.json', 'fee_plans.json']]
        before = [p.read_bytes() for p in paths]
        review.main()
        review.main()
        self.assertEqual([p.read_bytes() for p in paths], before)


class ClosureReviewValidationTests(unittest.TestCase):
    def test_validation_rejects_missing_duplicate_or_unsafe_evidence(self):
        from venues.closures import validate
        entry = review.reviewed_closures()[0]
        for records in [None, [entry, entry], [{**entry, 'id': ''}], [{**entry, 'checked_at': 'not-a-date'}],
                        [{**entry, 'summary': ''}], [{**entry, 'source_url': 'http://example.com/'}],
                        [{**entry, 'source_url': 'https://user:secret@example.com/'}]]:
            with self.subTest(records=records), self.assertRaises(ValueError):
                validate(records)
        self.assertEqual(validate([entry]), {review.CLOSED: entry})

    def test_closure_must_reference_an_existing_identity(self):
        from venues import closures
        with patch.object(closures, 'load', return_value={review.CLOSED: review.reviewed_closures()[0]}):
            with self.assertRaisesRegex(ValueError, 'unknown venue'):
                closures.attach([{'id': 'different-facility'}])

    def test_attach_preserves_input_and_original_confirmation_date(self):
        from venues import closures
        original = dict(id=review.CLOSED, sources=[], checked_at='2026-10-12', booking_url='https://example.com/',
                        fee_options=[{'amount': 19250}], availability_status='UNKNOWN')
        before = json.loads(json.dumps(original))
        with patch.object(closures, 'load', return_value={review.CLOSED: review.reviewed_closures()[0]}):
            actual, = closures.attach([original])
        self.assertEqual(original, before)
        self.assertEqual(actual['checked_at'], original['checked_at'])
        self.assertEqual(actual['availability_checked_at'], review.CHECKED)
        self.assertEqual(actual['booking_url'], original['booking_url'])
        self.assertEqual(actual['fee_options'], original['fee_options'])
        self.assertEqual(actual['availability_status'], 'SUSPENDED')


class December7VenueHttpTests(IsolatedAppHttpCase):
    def test_closed_gym_not_offered_in_default_html_or_page_api(self):
        row = next(r for r in review.get_catalog()['courts'] if r['id'] == review.CLOSED)
        params = {'v_q': row['name'], 'view': 'page', 'limit': 5}
        status, body, _ = self.request('/api/venues?' + urlencode(params))
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)['courts'], [])
        status, body, _ = self.request('/venues?' + urlencode({'v_q': row['name']}))
        self.assertEqual(status, 200)
        self.assertNotIn(review.CLOSURE_NOTE, body.decode())

    def test_explicit_history_filter_keeps_closed_gym_tariffs_and_booking(self):
        expected = next(r for r in review.get_catalog()['courts'] if r['id'] == review.CLOSED)
        status, body, _ = self.request('/api/venues?' + urlencode({'v_q': expected['name'], 'view': 'page',
            'v_show_suspended': '1', 'limit': 5}))
        self.assertEqual(status, 200)
        row, = json.loads(body)['courts']
        for key in ['id', 'booking_url', 'fee_options', 'fee_checked_at', 'cancellation', 'availability_note']:
            self.assertEqual(row.get(key), expected.get(key))
        self.assertEqual(row['availability_status'], 'SUSPENDED')

    def test_both_refund_sources_render_and_match_bounded_api(self):
        rows = {r['id']: r for r in review.get_catalog()['courts']}
        for policy in review.reviewed_policies():
            row = rows[policy['id']]
            status, body, _ = self.request('/venues?' + urlencode({'v_q': row['name']}))
            self.assertEqual(status, 200)
            self.assertIn(policy['source_url'], body.decode())
            self.assertIn(review.CHECKED, body.decode())
            status, body, _ = self.request('/api/venues?' + urlencode({'v_q': row['name'], 'view': 'page', 'limit': 5}))
            self.assertEqual(status, 200)
            actual = next(r for r in json.loads(body)['courts'] if r['id'] == row['id'])
            self.assertEqual(actual['fee_options'], row['fee_options'])
            self.assertEqual(actual['booking_url'], row['booking_url'])
            self.assertEqual(actual['cancellation'], policy)


if __name__ == '__main__':
    unittest.main()
