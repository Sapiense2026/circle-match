"""Append precise gym tariff scopes and distinct indoor/weather cancellation conditions."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.fees import validate
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews, entry

CHECKED = '2026-11-28'
BASE = '210c9913cf10ad57256b9fbbdafca7ea0d0fefa7'
CATALOGS = ROOT / 'outputs/venues/catalogs'
IVY = 'http://www.ivy-tennis-club.com/sub03.htm'
BUNKYO = 'https://www.city.bunkyo.lg.jp/b015/p007636.html'
MEGURO = 'https://www.city.meguro.tokyo.jp/sports/kusei/onlineservice/chuui.html'
NERIMA = 'https://www.city.nerima.tokyo.jp/shisetsu/shisetsu_yoyaku/sisetuyoyakuannnai.files/guidebook__202610302.pdf'
BUNKYO_IDS = ['tokyo-venue-42b1e0f4c6d7', 'tokyo-venue-241062f69861']
MEGURO_IDS = ['tokyo-venue-ec8de0668a02', 'tokyo-venue-19bdbd66ba0c',
              'tokyo-venue-14082e508e16', 'tokyo-venue-e34356792fd2', 'tokyo-gym-e4e044521f5b']
NERIMA_IDS = ['tokyo-venue-d66fde55e6bb', 'tokyo-venue-6b68c4cd3cfa',
              'tokyo-venue-7ef9ce6a423e', 'tokyo-venue-31d116cdad30', 'tokyo-venue-d69535c31bb2']
OTHER_RECHECKS = ['tokyo-venue-350a0d256f7b', 'tokyo-venue-554e93c69264',
    'tokyo-venue-fc31b1b81a63', 'tokyo-venue-692ae63adef9', 'tokyo-venue-71237581c393',
    'tokyo-venue-2e14b39dc02c', 'tokyo-venue-a74e54348f42', 'tokyo-venue-555e53ea3e30']
RECHECKS = BUNKYO_IDS + MEGURO_IDS + NERIMA_IDS + OTHER_RECHECKS
HOLDS = ['tokyo-venue-205d87234dd3', 'tokyo-sports-025', 'private-chitose', 'private-santopia', 'private-sakurada', 'private-ivy-hachioji']
REVIEWED_IDS = RECHECKS + HOLDS


def reviewed_fees():
    result = []
    for ident, source, amounts in [
        (BUNKYO_IDS[0], 'https://www.shisetsu-tds.jp/tokyo-bunkyo-sportscenter/fee/', (27800,27800,27800,37200)),
        (BUNKYO_IDS[1], 'https://www.shisetsu-tds.jp/tokyo-bunkyo-sogotaiikukan/fee/', (20800,17800,17800,24100)),
    ]:
        note = ('登録団体向けの競技場全面の通常貸切料金。午前9～12時と夜間18時30分～21時30分は3時間、'
            '午後I12時30分～15時と午後II15時30分～18時は2時間30分として別単位で保存。'
            '全面と分割面、個人入場料、他の室場、全日料金、減免料金は混ぜません。'
            '付帯設備・ボール・ラケット等は別です。団体登録は10名以上、在住・在勤・在学構成員の割合による優先条件は公式案内を確認してください。'
            '既存の概算レンジを一律の1時間料金に換算せず、確認できた全面の時間区分だけを追加しました。')
        labels = [('午前9:00～12:00', '競技場全面3時間'),
                  ('午後I12:30～15:00', '競技場全面2時間30分'),
                  ('午後II15:30～18:00', '競技場全面2時間30分'),
                  ('夜間18:30～21:30', '競技場全面3時間')]
        item = entry(ident, source, note, [(label, amount, unit) for (label,unit),amount in zip(labels,amounts)])
        result.append(dict(item, checked_at=CHECKED))
    return result


def policy(ident, source, summary):
    return dict(id=ident, checked_at=CHECKED, status='conditional', source_url=source, summary=summary)


def reviewed_policies():
    result = [policy(ident, BUNKYO,
        '熱中症特別警戒アラート時は体育館を含む全スポーツ施設の貸出を中止し、利用料金を全額還付。'
        '大型台風・計画運休・警戒レベル3高齢者等避難以上等による臨時閉館では該当時間帯を全額還付。'
        '閉館前の申出でも気象状況により全額還付の場合あり、施設の判断が必要。'
        '通常の雨・WBGT31以上等に対する屋外運動場の還付表を、この屋内体育館へ流用しません。'
        '自己都合取消の期限・料金・具体的還付手続きはこの気象案内では未確認。') for ident in BUNKYO_IDS]
    result += [policy(ident, MEGURO,
        '屋内施設の直前取消は利用日の5日前から。直前取消3回又は無断取消で、その時点から3か月間、抽選・空き予約不可。'
        '予約取消（自動取消を含む）又は支払期限切れの同じ時間帯を、同一団体が再予約することは不可。'
        'オンラインクレジット払いはシステム取消と別に還付手続きが必要。窓口払いは利用施設窓口で取消・還付申請し、利用承認書が必要。'
        '残日数に応じる具体的な還付率はこの注意事項で未確認。庭球場の3日前や屋外の天候不良時のペナルティ免除を屋内に適用しません。') for ident in MEGURO_IDS]
    result += [policy(ident, NERIMA,
        '現行予約ガイドは変更・取消を7日前までに行うよう案内。6日前からの変更・取消は利用予定日の翌日から30日間、'
        '連絡なく無断不使用なら利用予定日の翌日から90日間、システムから抽選・新規予約不可。取消を行った日の翌日からではありません。'
        '制限中も予約照会・取消・当選申請は可能、既に予約済みの利用日は有効。施設窓口への来館で空き枠申込は可能だが抽選申込は不可で、'
        '団体区分による受付期間の違いは残ります。これは利用制限の制度で、自動徴収される取消料金ではありません。'
        '当該スポーツ施設の金銭的取消料・還付率・悪天候時の免除条件は未確認。他の文化施設の取消料は流用しません。') for ident in NERIMA_IDS]
    return result


def main():
    rows = {r['id']: r for r in get_catalog()['courts']}
    fees, policies = reviewed_fees(), reviewed_policies()
    validate(fees)
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 26
    assert len(RECHECKS) == 20 and len(HOLDS) == 6 and len(policies) == 12
    assert set(REVIEWED_IDS) <= rows.keys()
    append_reviews(CATALOGS / 'fee_plans.json', fees)
    append_reviews(CATALOGS / 'cancellation_policies.json', policies)
    print(json.dumps(dict(reviewed=26, detailed_tariffs_added=2, newly_priced=0, policies_added=12)))


if __name__ == '__main__':
    main()
