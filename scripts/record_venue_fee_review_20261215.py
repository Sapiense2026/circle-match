"""Append one bounded public-calendar tariff without replacing legacy venue data."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.fees import validate
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews, entry
from record_venue_fee_review_20261210 import PRICED_RECHECKS

CHECKED = '2026-12-15'
BASE = '088f09d5bf01af455f802e81f774e24343bc3cf7'
CATALOGS = ROOT / 'outputs/venues/catalogs'
IVY = 'private-ivy-hachioji'
SOURCE = 'https://reserve.tennisbear.net/ivytennis'
HOLDS = ['tokyo-sports-025', 'tokyo-venue-205d87234dd3', 'private-chitose',
         'private-santopia', 'private-sakurada']
REVIEWED_IDS = HOLDS + [IVY] + PRICED_RECHECKS


def reviewed_fees():
    note = ('施設公式Web予約の2026年12月13～19日表示週で確認した、砂入り人工芝1面60分の表示料金。'
            '確認できた表示額は2,200円で、この確認範囲の最低・最高は同額です。'
            '土曜・ナイターを含む全曜日・全時間帯の固定料金や総額とは断定しません。'
            '公式サイトは2025年6月から日曜・祝日のレンタル貸出なしと告知しています。'
            '公式サイトの一般料金表には土日祝・ナイター3,300円も残っていますが、'
            '貸出停止の曜日や今回Webで未確認の料金を利用可能な枠料金へ混ぜません。'
            '税込区分・照明の追加有無は未確認。フリーコーチのレッスン利用は禁止です。')
    return [dict(entry(IVY, SOURCE, note, [
        ('Webカレンダー確認表示額（2026年12月13～19日表示週）', 2200, 'Web・砂入り人工芝1面・60分')
    ]), checked_at=CHECKED)]


def reviewed_policies():
    return [dict(id=IVY, checked_at=CHECKED, status='conditional', source_url=SOURCE,
        summary='施設公式Web予約の取消条件。7日前までは取消料0%（Webで手続き可）、'
        '6日前～前日は50%（電話）、当日0時以降は100%（電話）、無断不使用も100%。'
        '雨天は開始1時間前に施設が判断し、必ず電話確認。自己判断での無料取消や返金率は確認していません。'
        '公式サイトの一般案内には「3日前半額、当日全額」と表記差があるため、'
        'この記録はWeb予約の明示条件に限定し、他経路の無料期限へ転用しません。'
        'フリーコーチのレッスン利用は禁止。レンタル利用は付保適用外との案内があり、'
        '利用条件・料金・空き状況は申込前に施設側の最新案内を確認してください。')]


def main():
    rows = {row['id']: row for row in get_catalog()['courts']}
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 24
    assert all(not has_price(rows[ident]) for ident in HOLDS)
    assert all(has_price(rows[ident]) for ident in PRICED_RECHECKS)
    fees = reviewed_fees()
    validate(fees)
    append_reviews(CATALOGS / 'fee_plans.json', fees)
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=24, tariff_sets_added=1, newly_priced=1,
                          priced_rechecks=18, unpriced_holds=5, new_policies=1)))


if __name__ == '__main__':
    main()
