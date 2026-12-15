"""Append one verified indoor cancellation policy and preserve every existing tariff."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews

CHECKED = '2026-12-03'
BASE = '18c499a9ad220d815f2498fb7d35c120b1477fc3'
CATALOGS = ROOT / 'outputs/venues/catalogs'
KIRIGAOKA = 'tokyo-gym-a158d5ba41af'
KITA_GUIDE = 'https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010441.html'
SUGINAMI_HEAT = 'https://www.city.suginami.tokyo.jp/s032/21462.html'
REVIEWED_IDS = [
    'tokyo-sports-001', 'tokyo-sports-002', 'tokyo-sports-003', 'tokyo-sports-004', 'tokyo-sports-005', 'tokyo-sports-006',
    'tokyo-venue-ec8de0668a02', 'tokyo-venue-19bdbd66ba0c', 'tokyo-venue-14082e508e16', 'tokyo-venue-e34356792fd2',
    'tokyo-sports-029', 'tokyo-venue-a231a98caa19', KIRIGAOKA, 'tokyo-gym-bc35a0a1e3c2', 'tokyo-gym-132a18a63ed5',
    'tokyo-sports-025', 'tokyo-venue-205d87234dd3', 'tokyo-venue-b350e0713b8e', 'tokyo-venue-74f8af5c1bc3',
    'private-chitose', 'private-santopia', 'private-ivy-hachioji', 'private-sakurada', 'island-niijima-sports',
    'island-kozushima-center', 'tokyo-venue-3ffcbdafb4b2',
]
PRICED_RECHECKS = REVIEWED_IDS[:15]
HOLDS = REVIEWED_IDS[15:]


def reviewed_policies():
    return [dict(id=KIRIGAOKA, checked_at=CHECKED, status='conditional', source_url=KITA_GUIDE,
        summary='北区屋内スポーツ施設の貸切取消。支払前は予約システム、支払後は体育系窓口のみで受付（電話取消不可）。'
        '登録証・申請者の公的証明書・領収書を持参し、オンライン決済の場合は領収書不要。'
        '取消・現金還付の申請は団体登録メンバーのみで、登録外の代理人は委任状があっても不可。'
        '14日前までは支払済みなら全額還付又は振替、未払いなら取消手続き終了。'
        '13～7日前は半額還付又は振替、6日前～当日は還付・振替不可。'
        '未払いでも13日前以降は全額納付したうえで該当する還付条件を適用。'
        '同じ公式案内の屋内施設一覧に桐ケ丘体育館が含まれることを照合。'
        'これは屋内施設の条件で、天候による自動免除・雨天返金は確認していません。')]


def main():
    rows = {r['id']: r for r in get_catalog()['courts']}
    assert len(REVIEWED_IDS) == len(set(REVIEWED_IDS)) == 26
    assert set(REVIEWED_IDS) <= rows.keys()
    assert all(has_price(rows[i]) for i in PRICED_RECHECKS)
    assert all(not has_price(rows[i]) or (rows[i]['price_from'] is None
               and rows[i].get('fee_checked_at', '') > CHECKED) for i in HOLDS)
    append_reviews(CATALOGS / 'cancellation_policies.json', reviewed_policies())
    print(json.dumps(dict(reviewed=26, tariff_sets_added=0, newly_priced=0, policies_added=1)))


if __name__ == '__main__':
    main()
