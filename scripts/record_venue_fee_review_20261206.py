"""Append indoor-specific refund rules without changing tariff history."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews

CHECKED = '2026-12-06'
BASE = 'e8aff0d31d4f00745b6188da52c4a0fe5432ff54'
CATALOGS = ROOT / 'outputs/venues/catalogs'
CHIYODA = 'tokyo-venue-7688aee9e7f7'
MACHIDA = 'tokyo-venue-626edd16b268'
KUNITACHI = 'tokyo-gym-2c73268dcb25'
KOTO = ['tokyo-gym-4915b6226e0f', 'tokyo-gym-160a4dca7005',
        'tokyo-gym-ef5000c077c3', 'tokyo-gym-e04111d6d31d']
CHIYODA_SOURCE = 'https://shisetsu.mizuno.jp/storage/rel_doc/m-7501/48_09561215_10.pdf'
MACHIDA_SOURCE = 'https://www.city.machida.tokyo.jp/bunka/riyou/snet/snet01.files/guidobook20251009.pdf'
KUNITACHI_SOURCE = ('https://kuzaidan.or.jp/gym/wp-content/uploads/sites/6/2026/04/'
    '%E4%BA%88%E7%B4%84%E3%82%B7%E3%82%B9%E3%83%86%E3%83%A0%E8%B2%B8%E5%88%87%E5%88%A9%E7%94%A8%E6%A1%88%E5%86%85-gym.pdf')
KOTO_SOURCE = 'https://www.koto-hsc.or.jp/team/price'
REVIEWED_IDS = [
    'tokyo-sports-013', CHIYODA, 'tokyo-venue-57c3e8b46d11', 'tokyo-venue-f5aa09d14697',
    MACHIDA, 'tokyo-venue-357a53525a36', 'tokyo-venue-fc31b1b81a63', 'tokyo-venue-692ae63adef9',
    'tokyo-venue-71237581c393', 'tokyo-venue-2e14b39dc02c', KUNITACHI, 'tokyo-gym-9b00ba3ee03d',
    'tokyo-gym-51188a9f707c', 'tokyo-gym-3ca2e0f9828f', *KOTO, 'tokyo-gym-a0895ad55c99',
    'tokyo-gym-598414cefd93', 'tokyo-venue-c9686e23e983', 'tokyo-venue-4dd228f1be29',
    'tokyo-venue-6ef2e27d4758', 'tokyo-venue-19e707ad7cc0', 'tokyo-venue-10ee6c414d7f',
    'tokyo-venue-bca8b03f4b3b',
]
PRICED_RECHECKS = [ident for i, ident in enumerate(REVIEWED_IDS[:20]) if i not in [0, 9]]
TARIFF_HOLDS = [REVIEWED_IDS[0], REVIEWED_IDS[9], *REVIEWED_IDS[20:]]


def reviewed_policies():
    entries = [
        dict(id=CHIYODA, checked_at=CHECKED, status='conditional', source_url=CHIYODA_SOURCE,
             summary='指定管理者が現在リンクする団体利用上の注意。予約翌日から3営業日以内の20時までに支払い、未払いはキャンセル扱い。'
             '支払済み予約の取消は、資料の原文で「予約日の10営業日前、20時まで」に承認書とレシート（領収書）を持参すると半額返金。'
             '「予約日」の意味や営業日を利用日の暦日へ読み替えず、それ以後の返金・全額返金・屋内の天候免除はこの資料では未確認です。'
             '使用権の譲渡・転貸は禁止で、団体登録者以外は利用できません。'),
        dict(id=KUNITACHI, checked_at=CHECKED, status='conditional', source_url=KUNITACHI_SOURCE,
             summary='総合体育館専用の貸切利用案内。30日前までの取消は全額還付、15日前までの取消は半額還付と案内。'
             '総合体育館へ来館し、利用承認書兼領収書と利用者カードを提示します（本人以外の来館も可）。'
             'この資料から15日前より後の還付率・屋内の天候免除は確認できず、テニス場・サッカー場等の条件を転用しません。'
             '利用料支払前は予約取消可能で、支払期限までに未払いの場合は予約が自動取消。市内団体の優先登録は市内在住・在勤者のみ10名以上で、市外の方が1名でもいる場合は対象外です。'),
        dict(id=MACHIDA, checked_at=CHECKED, status='conditional', source_url=MACHIDA_SOURCE,
             summary='市公式スポーツ施設利用ガイドの取消・予約制限。本人が原則前日まで、やむを得ない当日取消も開始時刻前までにシステムで手続き。'
             '利用日の3週間前の日からの取消は1pt、無断取消や開始時刻後の取消は2pt。予約後60分未満の取消は対象外。'
             '利用予定月の翌々月に、団体は1ptで抽選・空き申込可能件数が1件減り、2pt以上は申込不可。ただし利用日の2週間前から制限なく申込可能。'
             '施設側が悪天候等で使用中止と判断した場合は取消手続き不要・ポイント対象外。屋内体育館の自己判断による雨天取消へ自動適用せず、金銭の取消料・還付率はこの資料では未確認です。'),
    ]
    summary = ('屋内体育館の団体貸切。申請完了・利用承認時点で支払義務が生じます。申請当日の取消は請求なしですが、利用当日の申請は取消不可。'
        '申請翌日から利用15日前までの取消は5割還付、利用14日前から当日は還付なし。災害発生等で利用取消となった場合は全額還付。'
        '屋外の3日前・2日前区分や雨天中止の全額還付を屋内へ転用しません。取消は江東区スポーツネット、窓口現金申請分は窓口で手続き。'
        '還付金は登録口座へ振込又は確定利用料と相殺。取消日1～11日は当月20日、12日～末日は翌月20日が振込日で、金融機関休業日は直前営業日（変更の場合あり）。'
        '未引落しの予約でも支払義務なしとは扱いません。')
    entries.extend(dict(id=ident, checked_at=CHECKED, status='conditional', source_url=KOTO_SOURCE,
                        summary=summary) for ident in KOTO)
    return entries


def main():
    rows = {r['id']: r for r in get_catalog()['courts']}
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 26
    assert len(PRICED_RECHECKS) == 18 and all(has_price(rows[i]) for i in PRICED_RECHECKS)
    assert rows[REVIEWED_IDS[0]]['availability_status'] == 'SUSPENDED'
    assert all(not has_price(rows[i]) or (rows[i]['price_from'] is None
               and rows[i].get('fee_checked_at', '') > CHECKED) for i in [REVIEWED_IDS[0], *REVIEWED_IDS[20:]])
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=26, tariff_sets_added=0, newly_priced=0, policies_added=7)))


if __name__ == '__main__':
    main()
