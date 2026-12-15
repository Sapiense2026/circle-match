"""Append scoped refund rules and preserve a verified closed gym's identity/history."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews

CHECKED = '2026-12-07'
BASE = '2d4c904e87fdbb4f6cebc6f0236a2f86a10c6245'
CATALOGS = ROOT / 'outputs/venues/catalogs'
CLOSED = 'tokyo-gym-160a4dca7005'
CLOSURE_URL = 'https://www.koto-hsc.or.jp/news/higashisuna_kaishu_202610/'
CLOSURE_NOTE = ('指定管理者の2026年9月20日告知により、2026年10月1日から2028年4月（予定）まで改修工事のため全館休館。'
                '再開確定まで通常検索から除外します。料金は過去の公表額として保持し、現在予約できることを意味しません。2026-12-07確認。')
CLOSURE_EVIDENCE = dict(title='公式休館案内（' + CHECKED + '確認）', url=CLOSURE_URL)
KOTO = 'tokyo-gym-cec46a3e403f'
TSUKIJI = 'tokyo-gym-62eea3b0216c'
KOTO_SOURCE = 'https://www.koto-hsc.or.jp/team/price'
TSUKIJI_SOURCE = 'https://chuo-shakyo.jp/wp-content/uploads/ippan_tebiki.pdf'
HOLDS = ['tokyo-sports-025', 'tokyo-venue-205d87234dd3', 'tokyo-venue-b350e0713b8e',
         'tokyo-venue-74f8af5c1bc3', 'private-chitose', 'private-santopia', 'private-ivy-hachioji', 'private-sakurada']
PRICED_RECHECKS = ['tokyo-venue-80dd6145978b', 'tokyo-venue-3d53586773a6', 'tokyo-venue-8376df208306',
    'tokyo-gym-f4ecc307371e', TSUKIJI, 'tokyo-gym-e29afd238620', 'tokyo-gym-e288b7e96c3d',
    'tokyo-gym-3d46bb173da3', 'tokyo-gym-bd292e78d64f', 'tokyo-gym-7e89cebed656', 'tokyo-gym-69b7200031f7',
    'tokyo-gym-1e9efd396b61', 'tokyo-gym-433a64ea1f99', KOTO, 'tokyo-gym-a4739eeaa050',
    'tokyo-gym-4f1d102ace47', 'tokyo-gym-7178502efd55']
PRICED_HOLD = 'tokyo-venue-27db04888b6c'
REVIEWED_IDS = HOLDS + [PRICED_HOLD] + PRICED_RECHECKS + [CLOSED]


def reviewed_policies():
    return [
        dict(id=KOTO, checked_at=CHECKED, status='conditional', source_url=KOTO_SOURCE,
             summary='屋内体育館の団体貸切。申請完了・利用承認時点で支払義務が生じ、未引落しでも支払義務なしとは扱いません。'
             '申請当日の取消は請求なしですが、利用当日の申請は取消不可。申請翌日から利用15日前までの取消は5割還付、利用14日前から当日は還付なし。'
             '災害発生等で利用取消となった場合は全額還付。屋外の3日前・2日前区分や雨天中止の全額還付を屋内へ転用しません。'
             '取消は江東区スポーツネット、窓口現金申請分は窓口で手続き。還付金は登録口座へ振込又は確定利用料と相殺。'
             '取消日1～11日は当月20日、12日～末日は翌月20日が振込日で、金融機関休業日は直前営業日（変更の場合あり）。'
             '前月以前の引落不能による再振替請求分とは相殺されません。'),
        dict(id=TSUKIJI, checked_at=CHECKED, status='conditional', source_url=TSUKIJI_SOURCE,
             summary='指定管理者が現在案内する2025年3月15日版「一般登録団体の手引き」の条件。一般登録団体は、一度支払った使用料の返金不可。'
             '社会教育関係登録団体・体育施設利用団体へ一般団体の条件を一律適用しません。未払い予約の取消締切・取消料の金額・屋内の天候免除は本資料では未確認です。'
             '個人登録不可、2名以上の団体で事前登録が必要。入室は施設使用料支払い後。利用権の譲渡・転貸は不可。'
             '営利目的の利用は不可で、ホール全体利用の例外を築地の屋内体育場へ転用しません。'),
    ]


def reviewed_closures():
    return [dict(id=CLOSED, checked_at=CHECKED, source_url=CLOSURE_URL, summary=CLOSURE_NOTE)]


def main():
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 27
    catalog = {r['id']: r for r in get_catalog()['courts']}
    assert all(not has_price(catalog[i]) or (catalog[i]['price_from'] is None
               and catalog[i].get('fee_checked_at', '') > CHECKED) for i in HOLDS)
    assert all(has_price(catalog[i]) for i in PRICED_RECHECKS + [PRICED_HOLD, CLOSED])
    append_reviews(CATALOGS / 'closure_reviews.json', reviewed_closures())
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=27, tariff_sets_added=0, newly_priced=0, policies_added=2, newly_suspended=1)))


if __name__ == '__main__':
    main()
