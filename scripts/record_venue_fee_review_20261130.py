"""Append source-qualified legacy tariffs without changing original venue identities."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'outputs'))
from venues.fees import validate
from venues.sports_catalog import get_catalog, has_price
from record_venue_fee_review_20261018 import append_reviews, entry

CHECKED = '2026-11-30'
BASE = '4d847ed891ceee2e18c7a076c94a87c14ba90e71'
CATALOGS = ROOT / 'outputs/venues/catalogs'
SHINJUKU = 'https://shinjuku-sportscenter.jp/wp-content/uploads/2026/06/%E6%96%99%E9%87%91%E8%A1%A8.pdf'
TAMA = 'https://tama-sports.com/wp/images/%E7%B7%8F%E5%90%88%E4%BD%93%E8%82%B2%E9%A4%A8%E5%88%A9%E7%94%A8%E6%96%99%E4%BB%A4%E5%92%8C8%E5%B9%B44%E6%9C%881%E6%97%A5%E3%81%8B%E3%82%89%EF%BC%89.pdf'
TAMA_GUIDE = 'https://www.city.tama.lg.jp/_res/projects/default_project/_page_/001/003/813/20206tebiki.pdf'
KITA = 'https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010407/'
SUGINAMI = 'https://www.city.suginami.tokyo.jp/s032/652.html'
KATSUSHIKA = 'https://spo.katsushika-web.net/group_guide/'
YUNAN = 'https://reserve.tennisbear.net/yunan'
ITABASHI = [
    ('tokyo-gym-7e89cebed656', 'kamiitabashi', 'fee-3', (8250,16500,13850,27700,13850,27700), '冷暖房は別途1時間1,700円。'),
    ('tokyo-gym-69b7200031f7', 'azusawa', 'fee', (8650,17300,14500,29000,14500,29000), '冷暖房は別途1時間1,700円。'),
    ('tokyo-gym-1e9efd396b61', 'higashiitabashi', 'fee', (9150,18300,14750,29500,14750,29500), '空調の追加料金は未確認。'),
    ('tokyo-gym-433a64ea1f99', 'akatsuka', 'fee', (4800,9600,6100,12200,7350,14700), '冷暖房は別途1時間1,100円。'),
]
LEGACY = ['tokyo-sports-028','tokyo-sports-044','tokyo-venue-350a0d256f7b','tokyo-gym-d0919cca3c1d'] + [r[0] for r in ITABASHI] + [
    'tokyo-gym-a4739eeaa050','public-hpsc-outdoor','kita-kirigaoka','kita-takinogawa',
    'suginami-kamiigusa','suginami-myoushoji','katsushika-okudo','katsushika-mizumoto','adachi-sogo']
NEW = ['private-tanashi-yunan']
HOLDS = ['tokyo-sports-025','tokyo-venue-205d87234dd3','tokyo-venue-b350e0713b8e',
    'tokyo-venue-74f8af5c1bc3','tokyo-venue-3ffcbdafb4b2','island-niijima-sports',
    'island-kozushima-center','tokyo-venue-224e0edf8fc0']
REVIEWED_IDS = LEGACY + NEW + HOLDS


def tariff(ident, source, note, prices):
    return dict(entry(ident, source, note, prices), checked_at=CHECKED)


def reviewed_fees():
    result = []
    slots = [('午前9:00～12:00','3時間'),('午後I12:45～15:00','2時間15分'),
             ('午後II15:15～17:30','2時間15分'),('夜間18:00～21:00','3時間')]
    result.append(tariff('tokyo-sports-028', 'https://www.city.fuchu.tokyo.jp/shisetu/supotu/taikukan/sogo/sogo.html',
        '市内登録団体・入場料等を徴収しない通常貸切。市外団体は1.5倍。第1体育室と第2体育室、3時間と2時間15分は別単位です。'
        '分割面・全日・個人利用・他室・付帯設備は含めません。準備・片付けを含みます。',
        [(room+'・'+label, amount, '市内団体・'+room+'全面・'+duration)
         for room,amounts in [('第1体育室',(8600,6700,6700,12000)),('第2体育室',(4500,3500,3500,6000))]
         for (label,duration),amount in zip(slots,amounts)]))
    result.append(tariff('tokyo-sports-044', 'https://www.city.suginami.tokyo.jp/s032/shisetsu/14541.html',
        '運動場の登録団体向け通常貸切。全面・半面を別単位とし、野球場・小運動場・庭球場の料金は混ぜません。'
        '少年団体・障害者団体は半額の区分あり。用具等は別、利用時間は季節で変わります。',
        [('運動場全面',9400,'運動場全面・2時間'),('運動場半面',4700,'運動場半面・2時間')]))
    slots = [('午前9:00～12:00','3時間'),('午後12:30～16:00','3時間30分'),
             ('夜間I16:30～19:00','2時間30分'),('夜間II19:30～22:00','2時間30分')]
    result.append(tariff('tokyo-venue-350a0d256f7b', SHINJUKU,
        '2026年4月1日改定の通常貸切料金表。大体育室は全面のみ、小体育室は別単位です。'
        '大体育室の午前・午後は照明電気料別途（全面1時間2,200円、午前6,600円・午後7,700円）。'
        '照明や付帯設備を含む総額ではありません。区内外の団体区分・減免は利用案内で確認が必要。'
        '分割面・他室・全日・個人入場料金は混ぜず、準備・片付けを含みます。営利利用不可。',
        [(room+'・'+label,amount,room+'・'+duration)
         for room,amounts in [('大体育室全面',(34700,40500,40500,40500)),('小体育室',(11700,13600,11200,11200))]
         for (label,duration),amount in zip(slots,amounts)]))
    result.append(tariff('tokyo-gym-d0919cca3c1d', TAMA,
        '2026年4月1日改定。市内団体の第1ホール全面貸切、全区分2時間45分。市外団体は倍額、子ども・障がい者団体は半額。'
        '入場料等を徴収する場合は最高入場料×100の追加料金、付帯設備別。団体登録は10名以上。'
        '第2ホールは運営者が9月から空調工事で使用不可と案内しており、その料金を利用可能な料金として掲載しません。'
        '第1ホール等を含む体育館全体の休館とは扱いません。分割面・全日・個人料金は除きます。',
        [(label,amount,'市内団体・第1ホール全面・2時間45分') for label,amount in zip(
            ['午前9:00～11:45','午後I12:30～15:15','午後II15:30～18:15','夜間18:30～21:15'],[9340,9340,9340,10660])]))
    for ident, slug, endpoint, amounts, aircon in ITABASHI:
        prices = []
        for index,(label,duration) in enumerate([('午前9:00～12:00','3時間'),('午後13:00～17:00','4時間'),('夜間18:00～21:00','3時間')]):
            for offset,area in enumerate(['半面','全面']):
                prices.append((label+'・'+area,amounts[index*2+offset],'競技場'+area+'・'+duration))
        result.append(tariff(ident, 'https://www.shisetsu-tds.jp/tokyo-itabashi-'+slug+'-taiikukan/'+endpoint+'/',
            '競技場の通常貸切。半面・全面、午前夜間3時間・午後4時間を別単位とし、個人入場・プール・武道場・全日料金は混ぜません。'
            +aircon+'器具等も別料金。利用者登録と団体区分による受付条件を確認してください。'
            '使用権の譲渡・転貸不可、営利目的は原則不可（施設の許可がある場合を除く）。', prices))
    result.append(tariff('tokyo-gym-a4739eeaa050', 'https://www.city.minato.tokyo.jp/sports/ryoukin.html',
        '団体貸切の2時間料金。アリーナ全面・半面とサブアリーナは別単位です。'
        '個人入場の区民500円・区外800円や他室の料金を混ぜません。団体登録・利用条件、付帯設備は別途確認が必要です。',
        [('アリーナ全面',17400,'アリーナ全面・2時間'),('アリーナ半面',8700,'アリーナ半面・2時間'),('サブアリーナ',10200,'サブアリーナ・2時間')]))
    result.append(tariff('public-hpsc-outdoor', 'https://www.jpnsport.go.jp/hpsc/facility/tennis/tabid/1443/Default.aspx',
        '平日9～12時のビジター利用、先着6名。1人1回950円で、1面1時間の貸切料金ではありません。'
        '2023年5月から受付再開、2026年度の年間利用申込は終了との案内。貸切利用や第三者への提供が可能とは確認できていません。',
        [('平日午前ビジター',950,'ビジター1人1回')]))
    for ident,page,season in [('kita-kirigaoka','1010411.html','桐ケ丘は12～3月の夜間第6回が利用不可。'),
                              ('kita-takinogawa','1010413.html','')]:
        result.append(tariff(ident, KITA+'1010410/'+page,
            '庭球場1面2時間の通常料金。夜間照明は別途2時間1,200円。11月15日～1月14日の15～17時枠は16～17時の照明料600円が別途必要。'
            +season+'区内・区外登録で受付条件が異なり、抽選は区内登録団体のみ。雨天時は利用30分前の施設判断を確認してください。',
            [('通常貸切（照明別）',1200,'庭球場1面・2時間')]))
    for ident,source,note in [
        ('suginami-kamiigusa','https://www.city.suginami.tokyo.jp/s032/shisetsu/14541.html','上井草スポーツセンター庭球場。'),
        ('suginami-myoushoji','https://www.suginami-ttm.com/myousyouji/group/','妙正寺体育館庭球場、9～17時。現金で利用当日に窓口払い。'),
    ]:
        result.append(tariff(ident, source, note+'登録団体向け1面2時間の通常料金。体育館や他室・運動場の料金は混ぜません。'
            '少年団体・障害者団体の減額区分は通常料金と区別して確認してください。',
            [('庭球場通常貸切',1500,'庭球場1面・2時間')]))
    result.append(tariff('katsushika-okudo', KATSUSHIKA,
        '奥戸総合スポーツセンター温水プール館のテニスコート1面2時間以内、税込。昼間1,200円、ナイター2,300円。'
        '16～18時は10～2月ナイター扱い、18時30分～20時30分は通年ナイター。照明込みのナイターと通常昼間を区別。'
        '事前登録・口座設定が必要、区外登録は抽選対象外。準備・整備を含み、悪天候時は現場判断。',
        [('昼間',1200,'庭球場1面・2時間以内'),('ナイター（照明込み）',2300,'庭球場1面・2時間以内')]))
    result.append(tariff('katsushika-mizumoto', KATSUSHIKA,
        '水元総合スポーツセンターのテニスコート1面2時間、税込。9～17時1,200円。17～19時は3～9月1,750円・10～2月2,300円、19～21時2,300円。'
        '季節と時間枠を併記し、多目的広場・アリーナの料金は混ぜません。事前登録・口座設定、区外は抽選対象外。準備・整備を含み悪天候時は現場判断。',
        [('9:00～17:00の各2時間枠',1200,'庭球場1面・2時間'),('17:00～19:00（3～9月）',1750,'庭球場1面・2時間'),
         ('17:00～19:00（10～2月）',2300,'庭球場1面・2時間'),('19:00～21:00',2300,'庭球場1面・2時間')]))
    result.append(tariff('adachi-sogo', 'https://www.city.adachi.tokyo.jp/sports/shisetsu/sousupo-out.html',
        'テニスコート1面1時間。昼間600円、夜間はG・H面のみ800円（照明込み）。夜間は3～11月の案内で12～2月には適用しません。'
        '季節・面番号の条件を確認してください。ボード・備品や無料3on3施設の料金は除きます。',
        [('昼間',600,'庭球場1面・1時間'),('夜間G・H面のみ（3～11月・照明込み）',800,'庭球場1面・1時間')]))
    result.append(tariff('private-tanashi-yunan', YUNAN,
        '公式公開WEB予約カレンダーの2026年11月30日表示週で確認した1面・6名までの枠料金。'
        '60分は2,400円・3,000円・4,900円、30分は2,450円の表示を確認。全日程の固定料金・曜日別体系とは断定しません。'
        '30分と60分は別単位。7名以上は追加1人1時間400円。電話予約とWEBは金額が異なり、利用前に現金払い。'
        '1人最大4コマ（1面1時間を1コマ）、WEB申込後2日以内の施設受付完了メールを待つ方式で即時確定とは扱いません。',
        [('WEBカレンダー60分・表示額A',2400,'WEB・1面6名まで・60分'),('WEBカレンダー60分・表示額B',3000,'WEB・1面6名まで・60分'),
         ('WEBカレンダー60分・表示額C',4900,'WEB・1面6名まで・60分'),('WEBカレンダー30分・表示額',2450,'WEB・1面6名まで・30分')]))
    return result


def policy(ident, source, summary):
    return dict(id=ident, checked_at=CHECKED, status='conditional', source_url=source, summary=summary)


def reviewed_policies():
    result = [policy('tokyo-venue-350a0d256f7b','https://shinjuku-sportscenter.jp/userguide1/',
        '利用日の1か月前の同日までの取消は全額、翌日から14日前までは半額、それ以降は返金なし。'
        '利用取消・利用料金返還申請書を窓口へ持参し、返金も窓口。承認後の変更は1か月前の同日まで、1予約1回限り。'
        '公園庭球場の別制度は流用しません。屋内施設の天候による特別還付条件は未確認。'),
        policy('tokyo-gym-d0919cca3c1d', TAMA_GUIDE,
        '支払後の自己都合取消は全額返金ではなく、利用月の前月1～15日は80%、その後利用日の3日前まで50%、2日前以降は返金なし。'
        '変更は7日前まで、同利用者番号・同条件で仮予約した枠へ1回限り。紙の承認書兼明細書を持ち体育館・武道館・温水プール窓口で手続き。'
        'キャッシュレス払いでも窓口で現金還付。オンライン払の明細書は利用日までにダウンロード・印刷が必要。'
        '利用者責任によらない理由等の100%還付は施設判断、30分以上利用した場合は対象外。屋外の通常雨天を屋内体育館の当然の免除とはしません。')]
    for ident in ['kita-kirigaoka','kita-takinogawa']:
        result.append(policy(ident,KITA+'1010409.html',
            '14日前まで取消は全額還付又は振替、13～7日前は半額還付又は振替、6日前～当日は振替不可。'
            '未払いでも13～7日前は全額支払後に半額を次回以降へ振替、6日前以降は全額支払が必要。'
            '支払前はシステム取消可、支払後は体育系窓口のみで電話不可。登録証・公的証明書・領収書（オンライン決済を除く）を持参。'
            '雨天等は利用30分前の施設判断を確認し、天候時の具体的な金額還付はこの取消表から推測しません。'))
    for ident in ['suginami-kamiigusa','suginami-myoushoji']:
        result.append(policy(ident,SUGINAMI,
            '7日前までの取消は制限なし。6日前～利用開始時刻までの取消は利用予定日の翌日から30日間、'
            '開始時刻までに取消しない無断不使用は翌日から90日間、抽選・空き枠申込・当選分利用確定が不可。'
            '利用予定施設の窓口で利用料金と同額を支払えば制限解除が可能ですが、自動徴収される取消料ではありません。'
            '利用枠の譲渡不可。金銭的還付率・通常雨天の免除条件はこの案内では未確認。'))
    result.append(policy('adachi-sogo','https://www.city.adachi.tokyo.jp/sports/shisetsu/yoyaku/okuagaishisetsuyoyaku.html',
        '適用開始2026年12月4日：仮予約・本予約の取消後、同じ内容の再申込を取消日から5日間制限。支払期限切れによる自動取消も対象。'
        '区内22か所の総合受付窓口で支払い本予約を確保する場合は再申込可の例外あり。確認日11月30日時点では施行前です。'
        '取消の金銭的手数料・還付率・天候時の条件はこの再申込案内から推測しません。'))
    return result


def main():
    rows = {r['id']:r for r in get_catalog()['courts']}
    fees, policies = reviewed_fees(), reviewed_policies()
    validate(fees)
    assert len(set(REVIEWED_IDS)) == len(REVIEWED_IDS) == 26
    assert len(fees) == 18 and len(policies) == 7
    assert set(REVIEWED_IDS) <= rows.keys()
    append_reviews(CATALOGS/'fee_plans.json',fees)
    append_reviews(CATALOGS/'cancellation_policies.json',policies)
    print(json.dumps(dict(reviewed=26,tariff_sets_added=18,legacy_details=17,newly_priced=1,policies_added=7)))


if __name__ == '__main__':
    main()
