"""Qualify legacy outdoor tariffs without replacing prior reviews or booking identities."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.fees import validate
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews, entry

CHECKED = '2026-12-02'
BASE = 'c1c37ef66972bf479a727192a2011851db20cb24'
CATALOGS = ROOT / 'outputs/venues/catalogs'
OIZUMI = 'tokyo-venue-d66fde55e6bb'
OIZUMI_SOURCE = 'https://www.city.nerima.tokyo.jp/shisetsu/koen/undo/oizumisakura.html'
HACHIOJI_GUIDE = 'https://www.city.hachioji.tokyo.jp/shisetsu/104/p005417.html'
TAMA_SOURCE = 'https://tama-sports.com/wp/images/%E5%BA%AD%E7%90%83%E5%A0%B4%E6%96%99%E9%87%91%E8%A1%A8.pdf'
TAMA_GUIDE = 'https://tama-sports.com/wp/images/%E3%82%B9%E3%83%9D%E3%83%BC%E3%83%84%E6%96%BD%E8%A8%AD%E3%81%AE%E5%88%A9%E7%94%A8%E6%89%8B%E5%BC%95%E3%81%8D20260525.pdf'
HACHIOJI = [
    ('hachioji-kamiyugi', 'p012116', 1500), ('hachioji-kuboyama', 'p012111', 1000),
    ('hachioji-dairiyato', 'p012113', 1000), ('hachioji-bessho', 'p012115', 1000),
    ('hachioji-otsuka', 'p012109', 1500), ('hachioji-odaira', 'p012112', 1000),
    ('hachioji-fujimori', 'p012108', 1500),
]
TAMA = ['tama-ichinomiya', 'tama-ipponsugi', 'tama-higashi', 'tama-narahara',
        'tama-atago', 'tama-nagayama', 'tama-suwakita', 'tama-kaidori', 'tama-renkoji']
NERIMA_GYMS = ['tokyo-sports-007', 'tokyo-sports-008', 'tokyo-sports-009', 'tokyo-sports-010',
               'tokyo-venue-6b68c4cd3cfa', 'tokyo-venue-31d116cdad30', 'tokyo-venue-d69535c31bb2']
HOLDS = ['tokyo-sports-025', 'tokyo-venue-205d87234dd3']
REVIEWED_IDS = HOLDS + [OIZUMI] + NERIMA_GYMS + [r[0] for r in HACHIOJI] + TAMA


def tariff(ident, source, note, prices):
    return dict(entry(ident, source, note, prices), checked_at=CHECKED)


def reviewed_fees():
    result = [tariff(OIZUMI, OIZUMI_SOURCE,
        '大泉さくら運動公園の多目的運動場通常貸切2時間。全面4,400円・半面2,200円を面積別に保存。'
        '照明時間の利用は別途1時間につき全面2,200円・半面1,100円加算。庭球場・駐車場・個人無料開放の料金とは混ぜません。'
        '団体登録が必要で、7日前までに団体予約がない枠は当日個人開放、ただし照明時間中の個人開放なし。'
        '開放状況は公式資料で確認し、貸切の確保済みとは扱いません。', [
            ('多目的運動場全面（照明別）', 4400, '多目的運動場全面・2時間'),
            ('多目的運動場半面（照明別）', 2200, '多目的運動場半面・2時間')])]
    for ident, page, amount in HACHIOJI:
        note = ('当該市公式施設ページに掲載されたテニスコート通常利用2時間の料金。16歳以上で本人の事前個人登録が必要。'
                '市内在住・在勤・在学以外の市外個人は抽選不可、空き申込も市内より遅い受付です。'
                '当日現地で利用申請・支払・承認後に利用。市外割増や未確認の学生割引を推測して設定しません。')
        if ident == 'hachioji-fujimori':
            note += '夜間照明は別途1回1,000円で、1時間料金へ換算しません。整備日・事業・荒天等の休場あり。'
        elif ident == 'hachioji-kuboyama':
            note += '公式開場時間は8時45分～16時45分。'
        else:
            note += '季節で開場時間が異なり、冬期の利用可能時間は公式案内で確認してください。'
        result.append(tariff(ident, 'https://www.city.hachioji.tokyo.jp/shisetsu/104/' + page + '.html',
                             note, [('通常利用・2時間（照明等別）', amount, 'テニスコート・2時間')]))
    for ident in TAMA:
        amount = 730 if ident == 'tama-ichinomiya' else 1030
        note = ('庭球場1面2時間の通常料金。現行指定管理者ページと現在案内される令和2年4月1日版の料金PDFを照合。'
                '市内・市外個人登録を別単位に保存。市内在住・在勤・在学で中学校卒業以上の方が市内個人登録対象、資格確認書類が必要。'
                '市外受付は市内より遅く、同じ料金表の存在だけで予約資格や空きを保証しません。'
                '障がい者減額は登録・証明等の確認が必要で通常料金に混ぜません。夜間照明は減額免除の対象外。')
        prices = [('市内個人登録・通常料金（照明別）', amount, '市内個人登録・庭球場1面2時間')]
        if ident == 'tama-narahara':
            note += '奈良原は市外登録者利用不可。一般料金表の市外額を利用可能な料金として掲載しません。'
        else:
            prices.append(('市外個人登録・通常料金（照明別）', amount * 2, '市外個人登録・庭球場1面2時間'))
        if ident in ['tama-ipponsugi', 'tama-renkoji']:
            note += '夜間照明は別途1時間以内につき市内520円・市外1,040円。点灯時間は月別開放表に従います。'
        if ident == 'tama-ichinomiya':
            note += '一ノ宮の庭球場730円で、同公園の球技場料金ではありません。'
        result.append(tariff(ident, TAMA_SOURCE, note, prices))
    return result


def policy(ident, source, summary):
    return dict(id=ident, checked_at=CHECKED, status='conditional', source_url=source, summary=summary)


def reviewed_policies():
    result = [policy(ident, HACHIOJI_GUIDE,
        '不要と分かり次第早めに取消。前日までは施設予約システム、当日は施設へ直接電話。'
        '屋外運動施設の当日取消・無断取消は、該当月の翌々月1日から3か月間、抽選と空き予約が不可。'
        '例：5月5日取消なら7月1日～9月30日で、利用日の翌日からではありません。'
        '制限開始前に確保した予約は有効。これは申込制限で、自動徴収の取消料とは扱いません。'
        '当該庭球場の金銭的取消料・雨天時の免除や返金率は未確認。屋内体育館の不還付条項を転用しません。')
        for ident, _, _ in HACHIOJI]
    for ident in TAMA:
        result.append(policy(ident, TAMA_GUIDE,
            '支払後の自己都合取消は80%還付から。利用月の前月1～15日まで80%、利用3日前まで50%、2日前以降は還付なし。'
            '天候等で使えない場合や利用者に責任のない理由は、利用日時以後5年以内に100%還付。ただし30分以上利用した場合は還付不可。'
            '変更は7日前まで、同条件で仮予約済みの枠と1回限り。同日同時間への変更不可。'
            '変更・取消・還付は総合体育館・武道館・温水プールの窓口で、紙の承認書兼明細書が必要。'
            'オンライン決済でも窓口現金還付のみで、承認書のダウンロード期限は利用日まで（未取得時の再発行不可）。'
            '連光寺の夜間照明はコイン又はコイン受取確認書類も必要。雨予報だけの自動返金とは扱いません。'))
    return result


def main():
    rows = {r['id']: r for r in get_catalog()['courts']}
    fees, policies = reviewed_fees(), reviewed_policies()
    validate(fees)
    assert len(set(REVIEWED_IDS)) == len(REVIEWED_IDS) == 26
    assert len(fees) == 17 and len(policies) == 16
    assert set(REVIEWED_IDS) <= rows.keys()
    append_reviews(CATALOGS / 'fee_plans.json', fees)
    append_reviews(CATALOGS / 'cancellation_policies.json', policies)
    print(json.dumps(dict(reviewed=26, tariff_sets_added=17, newly_priced=0, policies_added=16)))


if __name__ == '__main__':
    main()
