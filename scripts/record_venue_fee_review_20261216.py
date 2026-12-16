"""Append two precisely scoped official tariffs without replacing original venues."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.fees import validate
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews, entry
from record_venue_fee_review_20261214 import PRICED_RECHECKS

CHECKED = '2026-12-16'
BASE = '4fc766cf36aef307a86144fc6670825528003147'
CATALOGS = ROOT / 'outputs/venues/catalogs'
KOZUSHIMA = 'island-kozushima-center'
ARAKAWA = 'tokyo-venue-3ffcbdafb4b2'
RULE = 'https://www.vill.kouzushima.tokyo.jp/reiki/reiki_honbun/g159RG00000165.html'
ORDINANCE = 'https://www.vill.kouzushima.tokyo.jp/reiki/reiki_honbun/g159RG00000164.html?id=j12'
ARAKAWA_GUIDE = 'https://www.city.arakawa.tokyo.jp/a008/shisetsuannai/sisetuyoyaku/bunkashisetsu-riyou.html'
HOLDS = ['island-niijima-sports', 'tokyo-sports-025', 'tokyo-venue-205d87234dd3',
    'private-chitose', 'private-santopia', 'private-sakurada',
    'tokyo-venue-b350e0713b8e', 'tokyo-venue-74f8af5c1bc3']
REVIEWED_IDS = HOLDS + [KOZUSHIMA, ARAKAWA] + PRICED_RECHECKS


def tariff(ident, source, note, prices):
    return dict(entry(ident, source, note, prices), checked_at=CHECKED)


def reviewed_fees():
    return [tariff(KOZUSHIMA, RULE,
        '村公式施行規則第8条別表の通常使用料。開発総合センターの庭球場1面1時間で、金長運動公園のサッカー料金ではありません。'
        '通常600円、17時30分以降に夜間照明を使用する場合1,200円。夜間欄の1,200円を通常600円へ加算する別額とは扱いません。'
        '使用許可申請と施設の許可が必要。公共団体の公益利用等の免除、村内公共的グループ等の半額は申請・認定条件付きで別区分です。'
        'その無料・半額を通常料金へ混ぜず、税区分や追加費用は推測しません。空き枠・夜間利用可能日を保証しません。',
        [('通常（夜間照明使用以外）', 600, '庭球場1面・1時間'),
         ('17:30以降・夜間照明使用', 1200, '庭球場1面・1時間')]),
        tariff(ARAKAWA, ARAKAWA_GUIDE,
        '老人福祉センターの会議室1～3の一般団体向け有料貸室。各室の午前9～12時（3時間）は400円、夜間18～22時（4時間）は500円。'
        '区の文化施設案内と区公式ガイド131ページで一致する枠のみ掲載しています。'
        '午後は文化施設案内が13:40～17:00、ガイドが13:00～17:00と時間表記が異なるため、500円を同じ4時間枠として追加しません。'
        '利用は団体登録・受付条件の確認が必要で、営利等目的は不可。使用料は前納。高齢者団体の無料区分を一般の無料貸切へ転用しません。'
        '通常の個人利用・事業参加の無料案内とは別で、体育館やスポーツコートの料金ではありません。税区分は未記載、取消還付率・天候免除は未確認。',
        [(room + '・' + label, amount, '一般団体・' + room + '・1室・' + duration)
         for room in ['会議室1', '会議室2', '会議室3']
         for label, amount, duration in [('午前9:00～12:00', 400, '3時間'), ('夜間18:00～22:00', 500, '4時間')]])]


def reviewed_policies():
    return [dict(id=KOZUSHIMA, checked_at=CHECKED, status='conditional', source_url=ORDINANCE,
        summary='開発総合センター条例第8条・第9条。既納使用料は原則不返還。'
        '使用者の責めに帰さない理由で使用不能、使用日の前日までの取消申出、又は使用変更に相当の理由がある場合は、'
        '全部又は一部を返還できる規定です。前日までの申出だけで無料取消・全額返還が確定するわけではありません。'
        '具体的な返還率・手数料・当日取消負担・雨天時の自動免除は未確認。'
        '施行規則第7条では変更・取消を届け出る必要があり、実際の返還手続きは施設で確認してください。'
        '目的外利用、使用権の譲渡・転貸は禁止。使用終了・停止・取消時は原状回復と清掃が必要です。')]


def main():
    rows = {row['id']: row for row in get_catalog()['courts']}
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 26
    assert all(not has_price(rows[ident]) or (rows[ident]['price_from'] is None
        and rows[ident].get('fee_checked_at', '') > CHECKED) for ident in HOLDS)
    assert all(has_price(rows[ident]) for ident in PRICED_RECHECKS)
    fees = reviewed_fees()
    validate(fees)
    append_reviews(CATALOGS / 'fee_plans.json', fees)
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=26, tariff_sets_added=2, newly_priced=2,
        priced_rechecks=16, unpriced_holds=8, new_policies=1)))


if __name__ == '__main__':
    main()
