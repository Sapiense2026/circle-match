# 会場料金の公式確認: 2026-12-14

## 結果

- 東京都の既存24施設を確認。未確認のサッカー・ラグビー2施設、体育館16施設、新島と民間・島しょの庭球場6施設が対象。
- **新規料金追加0施設、取消・還付規定1施設を追加**。新島の料金は村の施設案内と観光案内所で不一致があるため未確認を維持する。条例の税加算条項から現地価格を推測しない。
- 1,206施設、料金掲載1,125、未確認81（通常検索対象70）の件数は不変。既存の料金表を照合した16施設についても、全施設の現在価格を保証するものではない。
- 基点main `06c880b100b581ccbb48484998e386e16df9f10a`。原カタログ、施設ID、予約URL、料金・取消・休館履歴、496件の公開窓口、非公開設定、転送量対策を保全する。環境変数・料金プラン・DBスキーマ・ログイン・応募・決済は変更しない。

## 24施設の確認範囲

表中の面積、施設種別、時間、市内外の額は別の課金単位・適用条件として扱う。固定額は最低額・最高額が同額。詳細な区分別の最低・最高額と原文取得日、適用条件は非公開の構造化調査記録に保存し、既存の公開料金データは変更していない。

| ID・施設 | 判定・料金の範囲 | 公式出典 |
| --- | --- | --- |
| `island-niijima-sports` / 新島スポーツ広場 テニスコート | 未確認を維持。村の施設案内は1面1時間840円・ナイター1,260円、観光案内所は880円。新たに条例による条件付き還付・転貸禁止を記録。 | [村施設案内](https://www.niijima.com/facility/sports/sportshiroba.html)、[観光案内所](https://niijima-info.jp/camp/)、[条例](https://www.niijima.com/reiki_int/reiki_honbun/g158RG00000198.html) |
| `tokyo-sports-025` / 北運動場（ラグビー場） | 現行案内の対象名は豊島五丁目グリーンスポーツ広場。元IDへの同定ができず、別施設の料金を移植しない。 | [北区](https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010432/1010434.html) |
| `tokyo-venue-205d87234dd3` / 府中朝日フットボールパーク | 公式大会専用で一般のグラウンド利用不可。クラブハウスの料金を一般サッカー場貸切料金にしない。 | [府中市](https://www.city.fuchu.tokyo.jp/shisetu/supotu/sakka/asahi.html) |
| `tokyo-sports-001` / 高円寺みんなの体育館 | 一般貸切2時間、全面6,000円・半面3,000円・1/4面1,500円を面積別に再照合。 | [杉並区](https://www.city.suginami.tokyo.jp/s032/shisetsu/14546.html) |
| `tokyo-sports-002` / 大宮前体育館 | 体育館2時間の6,000/3,000/1,500円。小体育室・個人使用料とは別。 | [杉並区](https://www.city.suginami.tokyo.jp/s032/shisetsu/14549.html) |
| `tokyo-sports-003` / TAC杉並区永福体育館 | 体育館2時間の6,000/3,000/1,500円。ビーチコート・個人利用とは別。 | [杉並区](https://www.city.suginami.tokyo.jp/s032/shisetsu/14544.html) |
| `tokyo-sports-004` / TAC杉並区上井草スポーツセンター | 体育館2時間、全面8,000円・半面4,000円・1/3面2,700円・1/4面2,000円・1/6面1,300円。減免と混ぜない。 | [杉並区](https://www.city.suginami.tokyo.jp/s032/shisetsu/14547.html) |
| `tokyo-sports-005` / 荻窪体育館 | 体育館2時間の6,000/3,000/1,500円。武道場・個人開放と分離。 | [杉並区](https://www.city.suginami.tokyo.jp/s032/shisetsu/14548.html) |
| `tokyo-sports-006` / TAC杉並区妙正寺体育館 | 体育館2時間の6,000/3,000/1,500円。庭球場や小体育室と分離。 | [杉並区](https://www.city.suginami.tokyo.jp/s032/shisetsu/14545.html) |
| `tokyo-venue-ec8de0668a02` / 八雲体育館 | 体育室3時間、区民8,000/9,900円・区外16,000/19,800円。午前と午後・夜間を区別。 | [目黒区](https://www.city.meguro.tokyo.jp/sports/shisetsu/sports/yakumo_kashikiritaiikushitsu.html) |
| `tokyo-venue-19bdbd66ba0c` / 目黒区民センター体育館 | 体育室3時間、区民6,600/8,200円・区外13,300/16,500円。区外額を丸めない。 | [目黒区](https://www.city.meguro.tokyo.jp/sports/shisetsu/sports/center_kashikiritaiikushitsu.html) |
| `tokyo-venue-14082e508e16` / 碑文谷体育館 | 体育室3時間、区民9,400/11,600円・区外18,800/23,300円。備品代と分離。 | [目黒区](https://www.city.meguro.tokyo.jp/sports/shisetsu/sports/himonya_taiikusitu_kasikiriri.html) |
| `tokyo-venue-e34356792fd2` / 駒場体育館 | 体育室3時間、区民8,700/10,800円・区外17,500/21,600円。時間帯と登録区分を保持。 | [目黒区](https://www.city.meguro.tokyo.jp/sports/shisetsu/sports/komaba_kashikiritaiikushitsu.html) |
| `tokyo-gym-6c42ed662bb9` / 国分寺市民スポーツセンター | 第一体育室2時間30分、全面6,000円・半面3,000円、市外200%。別の運動場の150%を移植しない。 | [国分寺市](https://www.city.kokubunji.tokyo.jp/shisetsu/sport/shimin/1004197.html) |
| `tokyo-venue-783dec2ff5f5` / 小平市民総合体育館 | 第2体育室2時間30分5,000円・市外7,500円。公的行事専用の第1体育室と混ぜない。 | [運営者](https://sports-kodaira.jp/group) |
| `tokyo-gym-a231878afdcf` / 小金井市総合体育館 | 令和6年度資料の大体育室、全面3時間6,600円・全日12時間26,400円等を再照合。面積・時間を分け、以後の改定の不存在までは断定しない。 | [市公式PDF](https://www.city.koganei.lg.jp/kosodatekyoiku/kyoikuiinkai/kakusyuzigyou/R6koganeinokyouiku.files/R6koganeinokyouiku.pdf) |
| `tokyo-venue-a28254e6f948` / 武蔵野総合体育館 | アリーナ1枠2時間45分。メイン全面10,620円、2/3面7,080円、半面5,310円、1/3面3,540円。サブ全面5,200円・半面2,600円、市外2倍。参加料徴収時の別規定を混合しない。 | [運営者PDF](https://www.musashino.or.jp/_res/projects/default_project/_page_/001/001/578/1001578-03.pdf) |
| `tokyo-gym-7178502efd55` / 稲城中央公園総合体育館 | 2時間50分。メイン全面10,720円・半面5,360円・1/3面3,580円、ウエルネス全面5,360円・半面2,680円。未登録・市外2倍。 | [運営者](https://inagisoutai.jp/facilities/177/) |
| `tokyo-gym-8107c9095a7c` / 水元総合スポーツセンター体育館 | メイン全面2時間10,200～15,500円、半面5,100～7,750円、サブ5,000～7,200円。全日12時間57,200/28,600/27,700円と分離。 | [運営者](https://spo.katsushika-web.net/group_guide/) |
| `private-chitose` / 千歳テニスクラブ | コート別の金額はあるが課金時間単位を確定できず保留。1人330円を1面料金にしない。既存の取消料率・天候判断を照合。 | [運営者](https://tennis.chitose.jp/rentalcoat/) |
| `private-santopia` / サントピアテニスパーク | FAQの体験レッスン・入会金・スクール月会費を一般の貸コート料金にしない。 | [運営者](https://www.santo-tc.co.jp/faq/) |
| `private-ivy-hachioji` / 八王子アイビーテニスクラブ | 既存URLの取得本文はフレーム対応案内のみ。現行の一般料金・単位を確認できず保留。 | [既存公式URL](http://www.ivy-tennis-club.com/) |
| `private-sakurada` / 桜田倶楽部・東京テニスカレッジ | 公式サイトからリンクされた予約先で天候・営利禁止を再照合。公開の案内本文に料金表はなく、予約枠を選択・申込せず保留。 | [運営者](https://www.sakurada-club.com/)、[公式予約先](https://www.tennisbear.net/place/430/info) |
| `island-kozushima-center` / 神津島村開発総合センター テニスコート | 全天候型1面は確認。金長運動公園のサッカー場料金をこの庭球場へ移植しない。 | [神津島村](https://www.vill.kouzushima.tokyo.jp/about/) |

## 取消・還付と未確認の境界

- 新島は条例第10条で既納使用料を原則不還付とし、利用者の責めに帰さない利用不能、又は前日までの取消・変更で理由が認められた場合に一部又は全部を還付できる。前日までの申出を自動の無料取消・全額還付と表現しない。還付率・当日取消の金銭負担・雨天の自動免除は未確認。第11条の目的外利用・利用権の譲渡・転貸禁止、第14条の指定管理時の読替条件も記録。
- 同条例の別表はテニス昼間800円・夜間1,200円に消費税等を加える規定だが、村の施設ページ・観光案内所との不一致を単純な税率計算で解消したことにしない。価格はnull、料金範囲は空のまま保全。夜間1,260円を昼間料金へ加算しない。
- 杉並6館は[公式取消案内](https://www.city.suginami.tokyo.jp/s032/652.html)を再照合。6日前以降の取消は30日、無断不使用は90日の申込制限。制限解除の支払選択肢を全取消に必須の手数料とはしない。
- 目黒4館は[公式注意事項](https://www.city.meguro.tokyo.jp/sports/kusei/onlineservice/chuui.html)を再照合。体育館の直前取消は5日前から。直前取消3回または無断不使用による3か月の制限、クレジット取消後の別途還付手続き等を保持。屋外庭球場の3日前・天候条件を屋内へ転用しない。
- 千歳は3日前30%、2日前・前日50%、当日70%、無断100%の既存規定と天候判断1時間前・電話確認を再照合。桜田は天候・コート不良時の1時間前判断・電話確認、営利のスクール・レッスン・イベント禁止を再照合。新しい取消規定とは数えない。

## 取得・検証

公開ページ29URLを通常の取得間隔・robots確認つきで取得。ログイン、問い合わせ送信、予約、支払い、施設への連絡は行っていない。新島のXHTMLはXML宣言付きのバイト列として解析し、HTML本文を失わず記録した。調査用処理のみで本番アプリの取得処理は変更しない。

小金井・武蔵野の2PDFは12月12日に取得した資料とSHA256が一致。既存の料金ページ画像を再目視し、列・面積・時間・金額の対応を照合。原資料の年次は保持し、確認日だけを根拠に現行改定がないとは断定しない。

会場・公開設定の既存回帰テストと新規の取消条件・未確認価格・履歴保全テストを計378件実行し、失敗・エラー・スキップ0件。隔離DBと外部通信を遮断したローカルサーバーで、PC1440px・スマホ390pxのChromeにより新島の未確認価格・新規規定と上井草の面積別5料金を各確認、計4画像を目視した。横はみ出し、破損画像、JSエラー、失敗リクエストなし。検証用サーバーは終了後に停止した。

本番は既存のRenderサービス `circle-match`（workspace `tea-d92j9m6rnols7398l8vg`、service `srv-d9378v67r5hc73bmv3cg`）のmain自動デプロイを使用し、設定変更や重複ビルドは行わない。新コミットのLiveと、公開ページ・絞り込みAPIの限定GETによる反映結果を確認後、非公開のリリース記録へ保存する。全カタログ・本番DBの取得や本番へのテスト申込は行わない。新たな本人操作は不要。
