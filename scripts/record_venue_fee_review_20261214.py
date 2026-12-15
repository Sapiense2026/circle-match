"""Append one sourced refund policy while retaining unresolved tariff conflicts."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews

CHECKED = '2026-12-14'
BASE = '06c880b100b581ccbb48484998e386e16df9f10a'
CATALOGS = ROOT / 'outputs/venues/catalogs'
NIIJIMA = 'island-niijima-sports'
SOURCE = 'https://www.niijima.com/reiki_int/reiki_honbun/g158RG00000198.html'
HOLDS = [NIIJIMA, 'tokyo-sports-025', 'tokyo-venue-205d87234dd3', 'private-chitose',
         'private-santopia', 'private-ivy-hachioji', 'private-sakurada', 'island-kozushima-center']
PRICED_RECHECKS = ['tokyo-sports-001', 'tokyo-sports-002', 'tokyo-sports-003',
    'tokyo-sports-004', 'tokyo-sports-005', 'tokyo-sports-006', 'tokyo-venue-ec8de0668a02',
    'tokyo-venue-19bdbd66ba0c', 'tokyo-venue-14082e508e16', 'tokyo-venue-e34356792fd2',
    'tokyo-gym-6c42ed662bb9', 'tokyo-venue-783dec2ff5f5', 'tokyo-gym-a231878afdcf',
    'tokyo-venue-a28254e6f948', 'tokyo-gym-7178502efd55', 'tokyo-gym-8107c9095a7c']
REVIEWED_IDS = HOLDS + PRICED_RECHECKS


def reviewed_policies():
    return [dict(id=NIIJIMA, checked_at=CHECKED, status='conditional', source_url=SOURCE,
        summary='新島スポーツ広場を対象施設に含む新島村スポーツ施設条例第10条・第11条の条件。'
        '既納使用料は原則不還付。ただし、利用者の責めに帰さない理由で利用不能となった場合、'
        '又は利用日の前日までの取消・変更申出で理由が認められる場合は、一部又は全部を還付できる規定です。'
        '前日までの申出だけで無料取消・全額還付が確定するわけではありません。'
        '具体的な還付率・手数料・当日取消の金銭負担・雨天時の自動免除は未確認。'
        '目的外利用、利用権の譲渡・転貸は禁止。指定管理時には第14条の利用料金等の読替規定があり、'
        '実際の利用許可条件・還付手続きは施設の案内に従ってください。'
        '料金は村施設案内の840円・夜間1,260円と観光案内所の880円に不一致があり、未確認を維持しています。'
        '条例別表の800円・1,200円と税加算条項から、現地の適用額を推測して設定しません。')]


def main():
    rows = {r['id']: r for r in get_catalog()['courts']}
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 24
    assert all(not has_price(rows[i]) or (rows[i]['price_from'] is None
               and rows[i].get('fee_checked_at', '') > CHECKED) for i in HOLDS)
    assert all(has_price(rows[i]) for i in PRICED_RECHECKS)
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=24, tariff_sets_added=0, newly_priced=0,
                          priced_rechecks=16, unpriced_holds=8, new_policies=1)))


if __name__ == '__main__':
    main()
