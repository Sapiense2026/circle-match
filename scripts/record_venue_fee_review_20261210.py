"""Append one court-specific cancellation source without changing old tariffs."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews

CHECKED = '2026-12-10'
BASE = '4452702593e0c938525c8b325efc72f0bf8682ec'
CATALOGS = ROOT / 'outputs/venues/catalogs'
NISHISUGAMO = 'tokyo-venue-2e14b39dc02c'
SOURCE = 'https://www.toshima-sougoutaiiku.com/pdf/guide_chartered.pdf'
HOLDS = ['tokyo-sports-025', 'tokyo-venue-205d87234dd3', 'tokyo-venue-b350e0713b8e',
         'tokyo-venue-74f8af5c1bc3', 'private-chitose', 'private-santopia', 'private-ivy-hachioji', 'private-sakurada']
PRICED_RECHECKS = ['tokyo-venue-f5aa09d14697', 'tokyo-venue-357a53525a36', 'tokyo-venue-fc31b1b81a63',
    'tokyo-venue-692ae63adef9', 'tokyo-venue-71237581c393', NISHISUGAMO, 'tokyo-gym-9b00ba3ee03d',
    'tokyo-gym-51188a9f707c', 'tokyo-gym-3ca2e0f9828f', 'tokyo-gym-b7451bddb3f3',
    'tokyo-gym-a0895ad55c99', 'tokyo-gym-598414cefd93', 'tokyo-gym-efd5e350238b',
    'tokyo-gym-e6782f27b40b', 'tokyo-gym-573105da20a9', 'tokyo-gym-46bb4a7e287c',
    'tokyo-gym-3fc84a0cf785', 'tokyo-sports-028']
REVIEWED_IDS = HOLDS + PRICED_RECHECKS


def reviewed_policies():
    return [dict(id=NISHISUGAMO, checked_at=CHECKED, status='conditional', source_url=SOURCE,
        summary='西巣鴨体育場の庭球場貸切に適用する、指定管理者の現行案内からリンクされた利用ガイドの条件。'
        '利用1週間前の同一曜日までに予約システムで取消手続き。1週間未満は登録カードを持参して施設窓口へ。'
        '電話のみの取消・1週間未満の取消・無断取消は、規定の使用料・照明料を全額負担します。'
        '利用料金は登録カード持参で利用当日の利用時間前に窓口払い。後払い予定でも遅い取消の負担がなくなるわけではありません。'
        '雨天等の使用可否は代表者が当日8時30分以降に施設へ電話確認し、最終判断は利用1時間前。'
        '雨天時の自動取消・全額還付や、屋内施設への雨天免除は本資料から確認していません。'
        '営利利用不可。現行案内に利用ガイドの一部変更注記があるため、利用直前の最新条件は施設の公式案内で確認してください。')]


def main():
    rows = {r['id']: r for r in get_catalog()['courts']}
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 26
    assert all(not has_price(rows[i]) or (rows[i]['price_from'] is None
               and rows[i].get('fee_checked_at', '') > CHECKED) for i in HOLDS)
    assert all(has_price(rows[i]) for i in PRICED_RECHECKS)
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=26, tariff_sets_added=0, newly_priced=0,
                          priced_rechecks=18, unpriced_holds=8, priced_recheck_holds=0, new_policies=1)))


if __name__ == '__main__':
    main()
