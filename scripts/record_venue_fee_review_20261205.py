"""Append two source-qualified indoor policies without changing tariffs or identities."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews

CHECKED = '2026-12-05'
BASE = '817b1f7770917f422f6ae733667249c3ee01a67e'
CATALOGS = ROOT / 'outputs/venues/catalogs'
SUNLIFE = 'tokyo-gym-ece12bfc054b'
CHOFU = 'tokyo-venue-be48cc26a9d5'
SUNLIFE_GUIDE = 'https://sunlifenerima.sakura.ne.jp/riyou.html'
CHOFU_GUIDE = 'https://www.city.chofu.lg.jp/documents/2475/dantai.pdf'
EDOGAWABASHI_FEE = 'https://www.shisetsu-tds.jp/tokyo-bunkyo-edogawabashitaiikukan/fee/'
REVIEWED_IDS = [
    'tokyo-sports-007', 'tokyo-sports-008', 'tokyo-sports-010', 'tokyo-venue-712511e56aa8',
    'tokyo-venue-cd769beb35fc', 'tokyo-venue-783dec2ff5f5', 'tokyo-venue-42b1e0f4c6d7', 'tokyo-venue-2aace9be38f2',
    'tokyo-venue-241062f69861', 'tokyo-venue-4422731f5921', 'tokyo-venue-76cc5329900e', 'tokyo-venue-a28254e6f948',
    'tokyo-venue-c39d95077093', 'tokyo-venue-a26a50d5b465', CHOFU, 'tokyo-gym-4eb031276843',
    SUNLIFE, 'tokyo-gym-4d7e676a9c85', 'tokyo-gym-348957c5e382', 'tokyo-gym-b4feff7afe32',
    'tokyo-venue-224e0edf8fc0', 'tokyo-venue-9f52d51c61cb', 'tokyo-venue-78cfa1010903',
    'tokyo-venue-c8cf7bf99ca9', 'tokyo-venue-19d02dcce634', 'tokyo-venue-dda23102caba',
]
PRICED_RECHECKS = REVIEWED_IDS[:20]
HOLDS = REVIEWED_IDS[20:]


def reviewed_policies():
    return [
        dict(id=SUNLIFE, checked_at=CHECKED, status='conditional', source_url=SUNLIFE_GUIDE,
             summary='指定管理者の利用案内では、予約システムより取消・変更を行います。'
             '利用日の7日前を過ぎる取消は「翌月以降の1ヵ月間」、無断キャンセルは「翌月以降3カ月間」の利用制限と案内。'
             '練馬区の一般スポーツ施設FAQにある利用翌日から30日・90日という起算へ読み替えません。'
             'この資料では取消料の金額・支払済み料金の還付条件・屋内施設の天候免除は確認できていません。'
             '営利を目的とする利用はできません。'),
        dict(id=CHOFU, checked_at=CHECKED, status='conditional', source_url=CHOFU_GUIDE,
             summary='市公式掲載の2026年11月発行・調布市総合体育館団体利用案内。'
             '大・小体育室と会議室は、利用日当日のキャンセルで1ヶ月間の予約停止、無断キャンセルで3ヶ月間の予約停止。'
             '別施設の取消期限や起算日を転用せず、事前取消の締切・取消料の金額・還付条件はこの資料では未確認です。'
             '利用料金は当日払いで、領収書と利用者名簿を体育館受付へ提示・提出。'
             '団体登録と活動するメンバー全員の登録が必要で、営利を目的とした団体・事業の利用はできません。'
             '屋外の雨天免除を屋内体育館へ自動適用しません。'),
    ]


def main():
    rows = {r['id']: r for r in get_catalog()['courts']}
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 26
    assert set(REVIEWED_IDS) <= rows.keys()
    assert all(has_price(rows[i]) for i in PRICED_RECHECKS)
    assert all(not has_price(rows[i]) or (rows[i]['price_from'] is None
               and rows[i].get('fee_checked_at', '') > CHECKED) for i in HOLDS)
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=26, tariff_sets_added=0, newly_priced=0, policies_added=2)))


if __name__ == '__main__':
    main()
