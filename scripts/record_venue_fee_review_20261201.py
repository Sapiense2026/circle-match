"""Qualify legacy field/court fees and preserve conflicting official cancellation guides."""
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'outputs'))
from venues.fees import validate
from venues.sports_catalog import get_catalog,has_price
from record_venue_fee_review_20261018 import append_reviews,entry

CHECKED='2026-12-01'
BASE='9848c826fbf0ae0d5a3f9dcb9302668a3284eff1'
CATALOGS=ROOT/'outputs/venues/catalogs'
FUCHU='https://www.city.fuchu.tokyo.jp/shisetu/supotu/'
NERIMA='https://www.city.nerima.tokyo.jp/shisetsu/koen/undo/nerima.html'
NERIMA_GUIDE='https://www.city.nerima.tokyo.jp/shisetsu/koen/undo/nerima.files/riyouhouhou_kyougijoudanntai.pdf'
COMMON_GUIDE='https://www.city.nerima.tokyo.jp/shisetsu/shisetsu_yoyaku/sisetuyoyakuannnai.files/guidebook__202610302.pdf'
FUCHU_COURTS=[
    ('fuchu-sumiyoshi','sumiyoshi',False),('fuchu-yotsuya','yotuya',False),
    ('fuchu-kotobuki','kotobuki',False),('fuchu-heiwa-mori','hewa',True),
    ('fuchu-oshidate','oshidate',False),('fuchu-nisshin2','nisindai2',False),
    ('fuchu-sakaecho','sakaecho',True),('fuchu-musashidai','musashidai',True),
    ('fuchu-momijigaoka','momijigaoka',False),('fuchu-momijigaoka2','momijigaokadai2',False),
    ('fuchu-wakamatsu','wakamatu',False),('fuchu-nishifu','nishifu',False),
    ('fuchu-kyodo-mori','shimin',True),
]
FIELD_IDS=['tokyo-sports-030','tokyo-sports-034','tokyo-sports-041','tokyo-sports-043']
TOSHIMA=['tokyo-venue-554e93c69264','tokyo-venue-fc31b1b81a63','tokyo-venue-692ae63adef9',
    'tokyo-venue-71237581c393','tokyo-venue-2e14b39dc02c','tokyo-venue-a74e54348f42']
HOLDS=['private-chitose','private-santopia']
REVIEWED_IDS=['tokyo-sports-013']+FIELD_IDS+TOSHIMA+HOLDS+[r[0] for r in FUCHU_COURTS]+['fuchu-koyanagi']

def tariff(ident,source,note,prices):
    return dict(entry(ident,source,note,prices),checked_at=CHECKED)

def reviewed_fees():
    result=[tariff('tokyo-sports-030',NERIMA,
        '登録団体の陸上競技場通常貸切。全面・半面、2時間・3時間を別単位に保存。'
        'グラウンドゴルフ等の人工芝部分のみの料金、多目的広場、会議室、一般開放の無料料金は混ぜません。'
        '2時間枠は6～7月15～17時・17～19時と10～3月15～17時、他の掲載枠は3時間。準備・原状回復を含み当日払い。'
        '施設専用PDFの登録要件は10名以上、過半数が区内在住・在勤・在学、代表者は18歳以上の区内在住・在勤・在学。'
        '営利・学校部活動・第三者への使用権譲渡不可。取消制限には共通案内との記載差があり、取消欄を確認してください。',
        [('通常貸切・全面3時間',9000,'陸上競技場全面・3時間'),('通常貸切・全面2時間',6000,'陸上競技場全面・2時間'),
         ('通常貸切・半面3時間',4500,'陸上競技場半面・3時間'),('通常貸切・半面2時間',3000,'陸上競技場半面・2時間')])]
    amounts=[('早朝6:00～9:00（4～10月）',10840,5420),('午前9:00～12:00',10840,5420),
             ('午後I12:00～15:00',12180,6090),('午後II15:00～18:00',13560,6780),('夜間18:00～21:00',14900,7450)]
    result.append(tariff('tokyo-sports-034','https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010391.html',
        '赤羽スポーツの森のグランド通常貸切。全区分3時間、全面と半面を別単位に保存。早朝6～9時は4～10月のみ。'
        '全日9～21時の割引料金、ミーティングルーム、ふれあいホール、個人利用を混ぜません。'
        '照明等の夜間使用料は別途1時間4,620円（半面2,310円）、電光掲示板等も別。登録区分・受付条件を確認してください。',
        [(label+'・'+area,amount,'グランド'+area+'・3時間') for label,full,half in amounts
         for area,amount in [('全面',full),('半面',half)]]))
    result.append(tariff('tokyo-sports-041','https://www.city.edogawa.tokyo.jp/e028/kuseijoho/gaiyo/shisetsuguide/bunya/sportsshisetsu/kasairugbysportspark.html',
        '2026年4月1日改定後のフィールド貸切。一般（高校生以上）1時間1,720円。小・中学生チームは無料だが個人には適用不可。'
        '両区分を別単位に保存し、一般公開の無料開放とは混ぜません。夜間照明は別途1時間1,050円、季節別の点灯時間は公式表で確認。'
        'えどねっとの区内外登録区分で抽選可否・受付時期が異なります。準備・片付けを含み当日払い、営利利用不可。'
        '温水シャワーは10月21日の追記で修理済み。古い故障案内だけを根拠に施設休止とは扱いません。',
        [('一般貸切（高校生以上・照明別）',1720,'一般・フィールド貸切1時間'),('小・中学生チーム貸切（個人不可・照明別）',0,'小中学生チーム・フィールド貸切1時間')]))
    result.append(tariff('tokyo-sports-043','https://www.city.suginami.tokyo.jp/s032/shisetsu/14543.html',
        '井草森公園の天然芝運動場、登録通常貸切2時間。全面9,400円・半面4,700円は面積別に保存。'
        '少年団体・障害者団体の半額区分と、個人登録の障害者利用条件は通常料金と別に確認。'
        '個人無料開放、他の運動場や駐車場料金を混ぜません。',
        [('天然芝全面・通常貸切',9400,'天然芝運動場全面・2時間'),('天然芝半面・通常貸切',4700,'天然芝運動場半面・2時間')]))
    for ident,slug,lighting in FUCHU_COURTS:
        note=('庭球場1面1時間の施設使用料。個人登録の市内・市外は別単位で保存。'
            '市内は府中市に住民登録がある方、市外在住者は市内在勤・在学でも市外区分です。高校生相当から個人登録可能で本人の窓口申請が必要。'
            'クラブ登録は市内のみ・10名以上等の別要件があり、市外クラブ登録可とは扱いません。'
            '未確認の学生割引・無料料金を設定しません。通常施設料と照明・備品等を混ぜません。')
        if lighting:
            note+='夜間照明の掲載額は市内1時間650円・市外1時間1,300円で、上記施設使用料には含めていません。'
        note+='雨天等の不使用は総合体育館へ申告し、振替・還付手続きを確認してください。雨予報だけで自動取消・返金とは扱いません。'
        result.append(tariff(ident,FUCHU+'tekyujo/'+slug+'.html',note,
            [('市内登録・施設使用料（照明別）',400,'市内登録・庭球場1面1時間'),('市外個人登録・施設使用料（照明別）',800,'市外個人登録・庭球場1面1時間')]))
    return result

def policy(ident,source,summary):
    return dict(id=ident,checked_at=CHECKED,status='conditional',source_url=source,summary=summary)

def reviewed_policies():
    result=[]
    for ident,_,_ in FUCHU_COURTS:
        result.append(policy(ident,FUCHU+'yoyaku/torikesi.html',
            '自己都合等の予約取消は原則、利用日の前月同日まで100%還付、10日前まで50%、9日前以降0%。'
            '月末・2月・年末年始の例外あり。1月29日～2月3日利用の1か月前期限、1月8～13日利用の10日前期限は12月28日。'
            '個人は登録者本人、団体は代表者が利用券控・取消申込書を持参し窓口手続き。代理人は委任状等が必要。'
            '予約誤りでも同じ率で、取消時の利用料全額返金を保証しません。還付端数には50円単位の切捨て規定あり。'
            '雨天等で使用できなかった料金は別の振替・還付制度で精算し、自己都合の取消率を一律に適用しません。'))
    result.append(policy('tokyo-sports-030',NERIMA_GUIDE,
        '公式資料の記載差あり、施設への適用確認が必要。施設専用PDFは7日前までの変更・取消を案内し、直前取消は翌月1日～末日の予約枠数1枠、'
        '無断取消は翌月1日～3か月後の末日まで各月1枠と記載。一方、現行の共通予約ガイドは6日前以降の取消で利用予定日の翌日から30日間、'
        '無断で90日間のシステム申込制限と案内し、この施設も対象施設一覧にあります。自動的にどちらかを採用せず、料金請求の規定とも混同しません。'
        '施設PDFは悪天候・猛暑の取消は必ず施設に連絡・協議し申込制限対象外と案内。雨予報だけの自動免除とは扱いません。金銭的取消料・還付率は未確認。'))
    result.append(policy('tokyo-venue-a74e54348f42','https://toshima-gym.com/rule/',
        '現行運営サイトは既納使用料を還付せず、団体貸切の自己都合による支払後の返金・利用枠移動不可と案内。'
        '旧別ドメイン料金ページには2週間前までの取消申請に関する記載があるが、現行案内では同じ期限を確認できず、現行の期限として断定しません。'
        '具体的な申請期限・未払い取消料・天候や休館時の例外は未確認。営利・報酬・撮影目的の利用不可。'))
    return result

def main():
    rows={r['id']:r for r in get_catalog()['courts']}
    fees,policies=reviewed_fees(),reviewed_policies()
    validate(fees)
    assert len(set(REVIEWED_IDS))==len(REVIEWED_IDS)==27
    assert len(fees)==17 and len(policies)==15
    assert set(REVIEWED_IDS)<=rows.keys()
    append_reviews(CATALOGS/'fee_plans.json',fees)
    append_reviews(CATALOGS/'cancellation_policies.json',policies)
    print(json.dumps(dict(reviewed=27,tariff_sets_added=17,newly_priced=0,policies_added=15)))

if __name__=='__main__':
    main()
