# Official Venue Follow-Up: 2026-12-10

## Outcome

- Reviewed **26 existing facilities**:18 unchanged sports tariff rechecks and eight unpriced public-catalog holds. No new facility, ID, booking URL or ordinary-rental tariff is created.
- **New tariff sets:0; newly priced facilities:0.** Inventory remains **1,206 total /1,125 priced /81 unpriced /70 active unpriced**. Unknown, restricted-use prices, individual admission and missing hourly units are not turned into free ordinary hire.
- Appended **one conditional cancellation/weather record** for Nishi-Sugamo tennis-court hire. Existing prices, dates and booking links remain untouched. The operator guide has a partial-change notice; that qualification is retained.
- Base main `4452702593e0c938525c8b325efc72f0bf8682ec` includes the latest December9/10 contact research and existing bandwidth controls. All496 public contacts, private holds, original catalogs, prior fee/policy/closure history, and user privacy overrides remain unchanged. No authentication, application, payment, environment, plan, schema or automation change.

## Sources and Exact Scope

Primary sources were fetched and checked on **2026-12-10 JST**. A fresh native cache contains40 bounded source reads. All returned HTTP-success bodies, but six had no usable parsed text and the Ivy source was only a frame shell; HTTP200 alone is not a tariff verification. Japanese rendered retrieval supplemented Ikebukuro, Nishi-Sugamo, Kumagawa and Fussa. A separate city registration guide added scope, not a cancellation schedule. The first Ikebukuro scrape reached an English translation notice; it was not accepted as tariff evidence, and a Japanese-language read returned the original city page. No proxy escalation, TLS relaxation, login, inquiry, reservation, payment or terms acceptance occurred.

| Existing ID / facility | Official source / scoped decision |
| --- | --- |
| `tokyo-sports-025` / 北運動場（ラグビー場） | [Official source](https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010432/1010434.html). 元のラグビー予約URLは豊島五丁目グリーンスポーツ広場を案内しており、北運動場の料金・取消条件へ転用しない。元ID・予約URLを保全。 |
| `tokyo-venue-205d87234dd3` / 府中朝日フットボールパーク（旧：朝日サッカー場） | [Official source](https://www.city.fuchu.tokyo.jp/shisetu/supotu/sakka/asahi.html). 条例別表第4の限定区分の額は確認できるが、現行市ページは競技連盟等による公式大会等に使用を限定し一般利用不可。通常のサークル向け貸切料金へ混ぜず、限定額は別記する。 |
| `tokyo-venue-b350e0713b8e` / 少年野球場（総合） | [Official source](https://www.city.musashimurayama.lg.jp/shisetus/sports/1001898.html). 市の野球場一覧と予約取消案内で同一性を確認したが、少年野球場（総合）の比較可能な料金は確認範囲で得られない。料金未掲載を無料としない。 |
| `tokyo-venue-74f8af5c1bc3` / 夢の島東少年野球場 | [Official source](https://www.city.koto.lg.jp/104010/bunkasports/sports/torikumi/6384.html). 市の施設一覧で少年用2面と管理先を確認。夢の島他球場の料金や一般成人の利用条件を借用しない。金額保留。 |
| `private-chitose` / 千歳テニスクラブ | [Official source](https://tennis.chitose.jp/rentalcoat/). プレーフィー1人330円とコート別の平日・土日・時間帯別金額はあるが、コート料金の課金時間単位が未記載。過去のキャンペーンの時間単位を補わない。既存取消率と天候判断を保全。 |
| `private-santopia` / サントピアテニスパーク | [Official source](https://www.santo-tc.co.jp/faq/). 公式FAQは限定時間のレンタル実施を案内するが比較可能なコート料金は未掲載。スクール月謝・体験・欠席条件をコート貸切と混ぜない。 |
| `private-ivy-hachioji` / 八王子アイビーテニスクラブ | [Official source](http://www.ivy-tennis-club.com/). 元HTTPサイトはフレーム外枠のみで本文を得られない。過去のHTTPS失敗を今回再確認済みとせず、TLS検証緩和やログインは行わない。金額保留。 |
| `private-sakurada` / 桜田倶楽部・東京テニスカレッジ | [Official source](https://www.sakurada-club.com/). 公式ページと直接リンクの施設予約案内で同一性・利用制限・天候判断を確認。時刻選択前には比較可能な額がなく、予約枠を選択せず金額保留。 |
| `tokyo-venue-f5aa09d14697` / 総合体育館 | [Official source](https://www.city.edogawa.tokyo.jp/documents/67566/ichiranv2.pdf). 令和8年4月適用の市公式PDF16ページを目視。主競技場全面の午前10,370円・午後13,820円・夜間20,730円は既存と一致。旧料金列やプールと混ぜない。 |
| `tokyo-venue-357a53525a36` / 荒川総合スポーツセンター | [Official source](https://www.city.arakawa.tokyo.jp/documents/1537/114_137.pdf). 区公式資料134ページを目視。午前3時間の大体育室全面20,400円・半面10,200円・小体育室8,100円を再確認。個人入場料・教室受講料と取消条件を混同しない。 |
| `tokyo-venue-fc31b1b81a63` / 南長崎スポーツセンター | [Official source](https://information.konamisportsclub.jp/trust/minaminagasaki-sp/pricing/). 運営者表の競技場8,800円/3時間・11,600円/4時間を再確認。夜間3時間15分や個人開放・入場料とは単位を混ぜず、既存額を変更しない。 |
| `tokyo-venue-692ae63adef9` / 巣鴨体育館 | [Official source](https://www.shisetsu-tds.jp/tokyo-toshima-sugamo-taiikukan/fee-2/). 運営者の利用案内・料金表で競技場午前3時間8,800円・午後4時間11,600円を再確認。登録や営利利用制限を保全。市の空本文だけを料金の根拠にしない。 |
| `tokyo-venue-71237581c393` / 池袋スポーツセンター | [Official source](https://www.city.toshima.lg.jp/501/bunka/sports/sports/003418/003496.html). 日本語の市公式本文で武道場の白木床・畳各3時間3,600円を再確認。プール・トレーニングの個人2時間入場料と区別。最初の翻訳サービス注意画面は料金証拠にしない。 |
| `tokyo-venue-2e14b39dc02c` / 西巣鴨体育場 | [Official source](https://www.city.toshima.lg.jp/501/bunka/sports/sports/003418/003476.html). 市の日本語本文で庭球場1面1時間1,000円の単価、実際の2時間又は3時間予約単位を再確認。運営者ガイド3・4ページの取消・天候条件を別記録で追記。 |
| `tokyo-gym-9b00ba3ee03d` / わくわく健康プラザ体育室 | [Official source](https://www.city.higashikurume.lg.jp/shisetsu/fukushi/hoken/1002100.html). 市の体育室表で全面一般2,400円/2時間・市外3,600円/2時間、半面1,200円/1,800円を確認。会議室・個人入場料と区別し、冷房なしの注意を保持。 |
| `tokyo-gym-51188a9f707c` / 東京ドームスポーツセンター東久留米(東久留米市スポーツセンター) | [Official source](https://www.city.higashikurume.lg.jp/shisetsu/siyouryou/1003417.html). 市公式表の改定後欄で第1体育室全面・半面・4分の1、平日2時間10分と土日祝2時間20分の6料金を確認。旧額と体育協会向け減免を混ぜない。 |
| `tokyo-gym-3ca2e0f9828f` / TAC東村山スポーツセンター | [Official source](https://www.higashimurayama-sportscenter.jp/?s=1&mode=h&type=group). 運営者PDFを目視。第2体育室早朝1時間50分3,100円、市内通常2時間30分4,300円、夜間2の2時間40分4,300円、市外は明記された倍額。7名以上・過半数要件と営利倍率は別条件。 |
| `tokyo-gym-b7451bddb3f3` / 有明アリーナ | [Official source](https://reserve.ariake-arena.tokyo/有明アリーナ利用料金表.pdf). 運営者Ver.9.0（2026年7月）2ページを目視。サブアリーナ入場料なしの全面・半面、平日・土日祝、4時間・全日12時間を再確認。興行・入場料あり・空調や照明を混ぜない。 |
| `tokyo-gym-a0895ad55c99` / 渋谷区スポーツセンター | [Official source](https://www.city.shibuya.tokyo.jp/shisetsu/sports-shisetsu/sports-center/sp0_spcenter2.html). 市の貸切表で大体育室半面7,000円・全面14,000円/2時間を再確認。個人利用・屋外施設・照明料金とは別。 |
| `tokyo-gym-598414cefd93` / 東京体育館 | [Official source](https://www.tef.or.jp/tmg/subarena/subarena_fee02.pdf). 運営者PDFを目視してアマチュアスポーツの表を照合。半面・全面、4時間・全日12時間、平日以外の定義と入場料区分を保全。抽出器が拾いにくかった上段を、別のスポーツ等の下段で代用しない。 |
| `tokyo-gym-efd5e350238b` / 熊川地域体育館 | [Official source](https://fussa-kumagawa.com/gym-1/). 描画済み運営者表で第1体育室1人90分の大人150円・小人70円を再確認。通常貸切はなし（大会・教室等を除く）で、個人入場料を団体貸切と表示しない。 |
| `tokyo-gym-e6782f27b40b` / 福生地域体育館 | [Official source](https://fussa-fussa.com/facility/?facility=facility_arena-2). 描画済み運営者表で第2体育室1時間の市内大人800円・小人400円・市外2,400円を再確認。市内料金は参加者全員が市内在住在勤在学。入場料徴収・営利倍率は別条件で、取消率は推測しない。 |
| `tokyo-gym-573105da20a9` / スイムスポーツセンター | [Official source](https://www.city.adachi.tokyo.jp/sports/shisetsu/swim.html). 区公式表で体育館全面・半面、午前3時間と午後夜間2時間30分、全日12時間を確認。無料の個人利用区分やプールを貸切料金に混ぜない。 |
| `tokyo-gym-46bb4a7e287c` / 総合スポーツセンター【足立区】 | [Official source](https://www.city.adachi.tokyo.jp/sports/shisetsu/sousupo-in.html). 区公式表で大体育室全面・半面・4分の1、小体育室の午前3時間・午後夜間2時間30分・全日12時間を確認。4分の1の丸めた公表額を単純割り算に置き換えない。 |
| `tokyo-gym-3fc84a0cf785` / 住友金属鉱山アリーナ青梅(青梅市総合体育館) | [Official source](https://www.omesports.net/facility/gymnasium). 運営者HTMLの貸切使用表で第1・第2スポーツホールの全面・半面・4分の1と3時間/4時間を確認。入場料徴収額は別。別途確認した画像はフロア図であり料金証拠ではない。 |
| `tokyo-sports-028` / 郷土の森総合体育館（府中市立総合体育館） | [Official source](https://www.city.fuchu.tokyo.jp/shisetu/supotu/taikukan/sogo/sogo.html). 市の貸切表で第1・第2体育室の市内団体午前3時間・午後2時間15分・夜間3時間を確認。個人一般公開料金・既存の府中市取消条件を変更しない。 |

## Restricted Asahi Tariffs Are Not Ordinary Hire

The current [city facility guide](https://www.city.fuchu.tokyo.jp/shisetu/supotu/sakka/asahi.html) restricts the grass pitch and club room to official competitions by relevant federations/associations or equivalent approved bodies; ordinary public use is unavailable. The [current ordinance, Table4](https://www1.g-reiki.net/city.fuchu.tokyo/reiki_honbun/g130RG00000266.html) nevertheless publishes the following restricted products. These are documented rather than mislabelled as ordinary circle-hire prices in the public catalog. The earlier hold is not a claim that the ordinance contains no pitch amounts.

| Authorized use category | Area and unit | Minimum / maximum JPY |
| --- | --- | --- |
| A: authorized groups other than groups made up exclusively of junior-high students or younger | Full ground /1h | 3,000 /3,000 |
| A: same eligibility | Half ground /1h | 1,500 /1,500 |
| B: authorized groups made up exclusively of junior-high students or younger | Full ground /1h | 1,500 /1,500 |
| B: same eligibility | Half ground /1h | 750 /750 |
| B: same eligibility | Quarter ground /1h | 350 /350 |
| Separate lighting charge, Table5; not included above | Full ground /1h | 4,000 /4,000 |
| Separate lighting charge, Table5; not included above | Half ground /1h | 2,000 /2,000 |

Clubhouse meeting-room/multipurpose-room charges and residency reductions are different products. No ordinary group eligibility, quarter-ground lighting amount, free cancellation or live availability is inferred. Source date:2026-12-10 JST; the public ordinary-hire price hold and original ID/booking URL remain.

## New Court Cancellation Record

`tokyo-venue-2e14b39dc02c`, **西巣鴨体育場**: the [current municipal page](https://www.city.toshima.lg.jp/501/bunka/sports/sports/003418/003476.html) links the [operator guide page](https://www.toshima-sougoutaiiku.com/guide.html), which links the [group-hire PDF](https://www.toshima-sougoutaiiku.com/pdf/guide_chartered.pdf). PDF pages3-4 were visually checked. Tennis cancellations are through the reservation system by the same weekday one week before use. Later cancellations require the registration card at the facility counter. Telephone-only, less-than-one-week and no-show cancellations incur the full prescribed use and lighting fees, despite normal use-day payment. This is not a municipal system suspension or an invented cash penalty.

For weather, the representative calls Nishi-Sugamo from08:30 on use day; the final decision is one hour before use. The guide does not establish automatic weather cancellation or a full-refund percentage, and outdoor weather exceptions are not extended to indoor rooms. Commercial use is prohibited. The current operator page warns of partial changes to the guide, so that warning remains in the stored policy. Existing1,000/hour unit pricing and mandatory2h/3h booking slots are unchanged, not a newly added tariff. Registration IDs and source links are not changed.

## Verification

The recorder is idempotent. **372 regression tests passed**, zero failures/errors/skips. Tests compare the three original catalogs, fee plans,496 public contacts and closure reviews byte-for-byte with the latest main base. The cancellation file is exactly the old ordered list plus this one sourced record. No existing tests were weakened or changed.

Six local Chrome checks covered the Nishi-Sugamo cancellation details, Tokyo Gym tariff details and the existing closed Higashi-Suna gym search at1440px and390px. Screenshots were visually inspected: no horizontal overflow, broken images, page errors or failed requests. Local testing blocked external traffic. Rendered PDF pages resolved extraction layout issues rather than substituting a different price category. The Ome floor-plan image was not used as tariff evidence; the actual HTML group-use table was read.

This data change requires the existing Render service to deploy after the normal main push. Exact commit, terminal Live status and bounded production page/API acceptance are recorded privately after completion; a push alone is not treated as deployment success. No full production catalog download, production DB query, reservation or load test is needed.
