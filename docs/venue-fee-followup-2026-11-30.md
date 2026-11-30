# Official venue follow-up: 2026-11-30

## Outcome

- Reviewed 26 existing records: 17 already-priced legacy records without structured tariff detail and nine unpriced records. Added 18 tariff sets, of which **one** is first-time price coverage (Tanashi Yunan); 17 refine already-known prices.
- Added seven conditional cancellation records. Previously reviewed policies are unchanged, including Yunan, Fuchu, Kamiigusa ground and both Katsushika courts.
- Unchanged 1,206-record inventory: **1,125 priced / 81 unpriced / 70 active unpriced**. Eight reviewed unknown amounts remain unknown, never zero.
- Base main `4d847ed891ceee2e18c7a076c94a87c14ba90e71` includes all 496 public-contact records. Preserve original three catalogs, facility IDs/names/booking URLs, prior tariff/policy entries and contact privacy. No runtime UI/auth/application/payment, environment, plan or schema change.

## Tariffs And Conditions

All sources below were read November 30 JST. Amounts are yen, with rooms, areas, durations and residency kept separate; no invented hourly conversion.

| Existing record | Official source and adopted scope |
| --- | --- |
| `tokyo-sports-028`: Fuchu Kyodo-no-Mori gym | [City tariff](https://www.city.fuchu.tokyo.jp/shisetu/supotu/taikukan/sogo/sogo.html): city groups, no admission charge. Full room 1 costs 8,600 morning / 12,000 evening per 3h; each 2h15 afternoon session 6,700. Room 2: 4,500 / 6,000 per 3h, 3,500 per 2h15. Outside-city multiplier 1.5 noted separately; split areas and equipment excluded. |
| `tokyo-sports-044`: Kamiigusa ground | [City tariff](https://www.city.suginami.tokyo.jp/s032/shisetsu/14541.html): full 9,400 / half 4,700 per 2h, separate area units. Youth/disabled-group reduction is not a universal discount. Baseball/small fields and tennis excluded. |
| `tokyo-venue-350a0d256f7b`: Shinjuku Sports Center | [April 2026 tariff PDF](https://shinjuku-sportscenter.jp/wp-content/uploads/2026/06/%E6%96%99%E9%87%91%E8%A1%A8.pdf), visually checked: full large gym 34,700/3h morning, 40,500/3h30 afternoon, 40,500/2h30 each evening; small gym separately 11,700 / 13,600 / 11,200 / 11,200. Large-gym morning/afternoon lighting is extra (6,600/7,700); not all-in prices. Group category remains subject to operator conditions. |
| `tokyo-gym-d0919cca3c1d`: Tama gym | [Current operator](https://tama-sports.com/facility/gym) and [April 2026 tariff](https://tama-sports.com/wp/images/%E7%B7%8F%E5%90%88%E4%BD%93%E8%82%B2%E9%A4%A8%E5%88%A9%E7%94%A8%E6%96%99%E4%BB%A4%E5%92%8C8%E5%B9%B44%E6%9C%881%E6%97%A5%E3%81%8B%E3%82%89%EF%BC%89.pdf), visually checked: city groups, hall 1 full, 2h45 each: 9,340 daytime / 10,660 evening. Outside-city double, youth/disabled groups half, admission-charge surcharge highest admission x100. Hall 2 is closed for air-conditioning works since September; do not publish its price as available or close the entire venue. Old city tariff URL returns 404. |
| `tokyo-gym-7e89cebed656`: Kamiitabashi | [Operator tariff](https://www.shisetsu-tds.jp/tokyo-itabashi-kamiitabashi-taiikukan/fee-3/): morning half/full 8,250/16,500 (3h); afternoon 13,850/27,700 (4h); evening 13,850/27,700 (3h). Air conditioning extra 1,700/h. |
| `tokyo-gym-69b7200031f7`: Azusawa | [Operator tariff](https://www.shisetsu-tds.jp/tokyo-itabashi-azusawa-taiikukan/fee/): morning half/full 8,650/17,300 (3h); afternoon 14,500/29,000 (4h); evening 14,500/29,000 (3h). Air conditioning extra 1,700/h. |
| `tokyo-gym-1e9efd396b61`: Uemura Kaga | [Operator tariff](https://www.shisetsu-tds.jp/tokyo-itabashi-higashiitabashi-taiikukan/fee/): morning half/full 9,150/18,300 (3h); afternoon 14,750/29,500 (4h); evening 14,750/29,500 (3h). Air-conditioning surcharge unverified; do not copy another gym's amount. |
| `tokyo-gym-433a64ea1f99`: Akatsuka | [Operator tariff](https://www.shisetsu-tds.jp/tokyo-itabashi-akatsuka-taiikukan/fee/): morning half/full 4,800/9,600 (3h); afternoon 6,100/12,200 (4h); evening 7,350/14,700 (3h). Air conditioning extra 1,100/h. All four Itabashi entries retain registration, equipment and transfer/commercial-use restrictions. |
| `tokyo-gym-a4739eeaa050`: Minato | [City tariff](https://www.city.minato.tokyo.jp/sports/ryoukin.html): arena full 17,400 / half 8,700 and subarena 10,200, each 2h and separate area units. Personal-entry fees not mixed. |
| `public-hpsc-outdoor` | [JSC official guide](https://www.jpnsport.go.jp/hpsc/facility/tennis/tabid/1443/Default.aspx): visitor 950 **per person per visit**, weekdays 09-12, first six people. Not a per-court hourly hire price. Annual-2026 applications closed. |
| `kita-kirigaoka`, `kita-takinogawa` | [Kirigaoka](https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010407/1010410/1010411.html), [Takinogawa](https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010407/1010410/1010413.html): 1 court 1,200/2h, lighting extra 1,200/2h; November15-January14 15-17 session has 600 for 16-17 lighting. Kirigaoka December-March evening slot unavailable. Lottery restricted to resident groups. |
| `suginami-kamiigusa`, `suginami-myoushoji` | [Kamiigusa](https://www.city.suginami.tokyo.jp/s032/shisetsu/14541.html), [Myoshoji](https://www.suginami-ttm.com/myousyouji/group/): 1 court 1,500/2h, registered-group normal rates. Not indoor hall rental prices. |
| `katsushika-okudo`, `katsushika-mizumoto` | [Operator detailed tariff](https://spo.katsushika-web.net/group_guide/): Okudo 1,200 daytime / 2,300 night per court/2h; October-February 16-18 is night. Mizumoto each 2h: 09-17 1,200; 17-19 March-September 1,750, October-February 2,300; 19-21 2,300. Seasonal distinctions retained. |
| `adachi-sogo` | [City facility guide](https://www.city.adachi.tokyo.jp/sports/shisetsu/sousupo-out.html): 1 court/1h 600 daytime; only G/H night courts 800 including lighting, March-November, not winter. |
| `private-tanashi-yunan` | [Official public booking calendar](https://reserve.tennisbear.net/yunan), native unauthenticated Chrome and screenshot: visible week November30 shows 2,400 / 3,000 / 4,900 per court/60min, 2,450/30min, each up to six people. These are observed slots, not a guaranteed all-date schedule. Person 7+ extra 400/person/hour. Telephone tariff differs; cash before use. No slot selected/submitted. Facility confirmation email within two days, not instant confirmation. |

## Cancellation Updates

| Records | Source and scoped terms |
| --- | --- |
| Shinjuku Sports Center | [Operator guide](https://shinjuku-sportscenter.jp/userguide1/): full refund through same calendar day one month before; half through 14 days before; none later. Written counter application, counter refund. Changes once, through one month before. Do not borrow park-court rules. |
| Tama gym | [Current municipal handbook](https://www.city.tama.lg.jp/_res/projects/default_project/_page_/001/003/813/20206tebiki.pdf), printed p4 visually checked: self-cancellation after payment starts at 80% refund in preceding month's days1-15, then 50% through three days before, none from two days before. Paper approval statement and counter procedure required, including online card payments; cash refund. No automatic indoor rain waiver. |
| Kita two courts | [City tennis guide](https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010407/1010409.html): through14 days full refund/credit; 13-7 half; six days-day no credit. Unpaid bookings can still require full payment. Paid cancellation counter-only, no phone; required documents stated. Rain decision is facility-specific; no inferred refund amount. |
| Suginami two courts | [City system rules](https://www.city.suginami.tokyo.jp/s032/652.html): through7 days unrestricted; from6 days until start, restriction for30 days after planned-use day; no-show90 days. Optional fee-equivalent payment lifts restriction, not automatic cash cancellation fee. |
| Adachi tennis | [City system notice](https://www.city.adachi.tokyo.jp/sports/shisetsu/yoyaku/okuagaishisetsuyoyaku.html): effective **December4,2026**, five-day block on reapplying for same cancelled booking, including unpaid automatic cancellation; paid-counter exception. Not yet effective on review date; not a cash cancellation fee. |

## Holds And Limits

- `tokyo-sports-025`: Kita ground rugby identity differs from the current linked Toyoshima-gochome guide; do not transplant tariffs.
- `tokyo-venue-205d87234dd3`: [Fuchu Asahi](https://www.city.fuchu.tokyo.jp/shisetu/supotu/sakka/asahi.html) ground for qualifying official competitions; clubhouse meeting-room prices are not ground prices.
- `tokyo-venue-b350e0713b8e`: Musashimurayama junior baseball ground, no explicit ground charge/free basis established; previous cancellation retained.
- `tokyo-venue-74f8af5c1bc3`: Yumenoshima East junior baseball, generic indoor/outdoor overview is not a tariff.
- `tokyo-venue-3ffcbdafb4b2`: Arakawa senior center, no qualified facility rental amount; another community center's tariff or senior admission not substituted.
- `island-niijima-sports`: official HTTP200 but nonextractable tariff evidence; not assumed free.
- `island-kozushima-center`: tennis location identified, but displayed Kanenaga ground charges are another facility.
- `tokyo-venue-224e0edf8fc0`: Manekineko Shimokitazawa store, no qualified store tariff from accessible page. Prior PDF robots restriction respected, shared promotion not a store price.
- Itabashi detailed booking handbook exceeded the existing bounded reader's 8MiB limit; not an access ban, and no cancellation deadline invented. Minato and HPSC cancellation amounts remain unverified.

## Verification

All 314 venue/current-contact regression tests passed. Focused checks cover first-time coverage versus legacy detail, adopted unit ranges, lighting, partial closure, seasons, future-effective cancellation and original catalog/contact/review preservation. Historical tests retain immutable prefixes while allowing later append-only research. Recorder is idempotent. Four native Chrome desktop/mobile scenarios passed with no request/page errors, broken images or horizontal overflow; screenshots were visually inspected and the isolated preview stopped. Exact main/Render Live and bounded production results are retained in private release evidence, not inferred from a successful push.
