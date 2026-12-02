# Official venue follow-up: 2026-12-02

## Outcome

- Reviewed **26 existing facilities**: two unresolved fields, Oizumi Sakura field, seven Nerima gyms, seven Hachioji courts and nine Tama courts.
- Added **17 structured tariff sets**, all refinements of legacy prices, **zero first-time price coverage**; added **16 conditional cancellation/refund records**. Seven existing gym tariff records were rechecked, not replaced. Earlier tariffs/policies, original three catalogs, IDs, names, booking URLs and 496 public-contact records remain unchanged.
- Inventory remains **1,206 total / 1,125 priced / 81 unpriced / 70 active unpriced**. Unknown amounts are not zero. Base main `c1c37ef66972bf479a727192a2011851db20cb24` includes the preceding venue release and contact-candidate hold documentation. No application, login, application-submission, payment, environment, plan or schema change.

## Adopted Tariffs

All evidence below was read December 2 JST. Amounts are yen; no inferred hourly conversion, resident eligibility, student discount or lighting inclusion.

| Existing record | Official evidence and qualified amount |
| --- | --- |
| `tokyo-venue-d66fde55e6bb`, Oizumi Sakura | [City facility](https://www.city.nerima.tokyo.jp/shisetsu/koen/undo/oizumisakura.html), updated December 1: multipurpose field full 4,400/2h, half 2,200/2h, separate area units. Lighting extra full 2,200/h or half 1,100/h. The adjacent tennis tariff and free individual opening are not field-hire prices. Group registration required; unreserved seven-day-cutoff slots open individually on use day, but not during lighting hours. No claim a slot is held. Existing November 28 cancellation retained. |
| `hachioji-kamiyugi` | [Kamiyugi](https://www.city.hachioji.tokyo.jp/shisetsu/104/p012116.html): normal court use 1,500/2h. |
| `hachioji-kuboyama` | [Kuboyama](https://www.city.hachioji.tokyo.jp/shisetsu/104/p012111.html): 1,000/2h; listed opening 08:45-16:45. |
| `hachioji-dairiyato` | [Dairiyato](https://www.city.hachioji.tokyo.jp/shisetsu/104/p012113.html): 1,000/2h. |
| `hachioji-bessho` | [Bessho](https://www.city.hachioji.tokyo.jp/shisetsu/104/p012115.html): 1,000/2h. |
| `hachioji-otsuka` | [Otsuka](https://www.city.hachioji.tokyo.jp/shisetsu/104/p012109.html): 1,500/2h. |
| `hachioji-odaira` | [Odaira](https://www.city.hachioji.tokyo.jp/shisetsu/104/p012112.html): 1,000/2h. |
| `hachioji-fujimori` | [Fujimori](https://www.city.hachioji.tokyo.jp/shisetsu/104/p012108.html): 1,500/2h, lighting extra **1,000 per use**, not per hour. Maintenance, public programs and severe weather can close courts; do not mark the whole venue permanently suspended. |
| `tama-ichinomiya` | [Currently linked official tariff PDF](https://tama-sports.com/wp/images/%E5%BA%AD%E7%90%83%E5%A0%B4%E6%96%99%E9%87%91%E8%A1%A8.pdf), visually checked, and [operator page](https://tama-sports.com/facility/tennis): one court/2h, city individual 730, outside-city individual 1,460, separate registration units. PDF explicitly identifies the tennis court; do not copy the separate same-park ballfield tariff or the HTML table's ballfield label typo. |
| `tama-ipponsugi`, `tama-higashi`, `tama-atago`, `tama-nagayama`, `tama-suwakita`, `tama-kaidori`, `tama-renkoji` | Same official tariff and operator page: one court/2h, city individual 1,030, outside-city individual 2,060, separate units. Only Ipponsugi and Renkoji have extra lighting listed: 520 city / 1,040 outside for up to 1h. Seasonal lighting follows the linked opening table, not a flattened merged-cell reading. |
| `tama-narahara` | Same tariff, but the [current registration/use handbook](https://tama-sports.com/wp/images/%E3%82%B9%E3%83%9D%E3%83%BC%E3%83%84%E6%96%BD%E8%A8%AD%E3%81%AE%E5%88%A9%E7%94%A8%E6%89%8B%E5%BC%95%E3%81%8D20260525.pdf), printed pp1,13, excludes outside-city registrants. Adopt **city individual 1,030/court/2h only**; do not publish the general table's doubled amount as an available outside-city rate. |

[Hachioji reservation guide](https://www.city.hachioji.tokyo.jp/shisetsu/104/p005417.html): personal registration from age16, applicant in person. Nonresident/non-worker/non-student outside-city users cannot enter the lottery and have later open-booking access (preceding month16 versus7). Pay/apply at the facility on use day before play. An outside-city surcharge or student discount is not confirmed and is not invented. Normal listed court amounts retain their own two-hour units.

Tama's currently linked tariff PDF is dated April 1,2020; it is not represented as a 2026 price revision. Its figures agree with the current operator HTML. The current handbook requires completed junior-high education and city residence/work/study for city individual registration, with qualifying documents; outside-city access opens later and excludes Narahara. Disability reduction requires registration/proof and is not mixed into normal rates; lighting is excluded from reduction. Original source catalogs and booking links are not changed.

## Cancellation And Refunds

- **Seven Hachioji courts:** the city reservation guide says cancel promptly, through the system until the preceding day and directly by phone on use day. Same-day/no-show outdoor cancellations restrict lottery and new open bookings for three months **starting the first day of the month after next**. Example: May5 leads to July1-September30, not the day after use. Previously secured reservations remain valid. These are booking restrictions, not an invented monetary cancellation charge. Court-specific cash charges, rain exceptions and refund rates remain unconfirmed; indoor-gym nonrefund clauses are not copied to courts.
- **Nine Tama courts:** [current operator handbook](https://tama-sports.com/wp/images/%E3%82%B9%E3%83%9D%E3%83%BC%E3%83%84%E6%96%BD%E8%A8%AD%E3%81%AE%E5%88%A9%E7%94%A8%E6%89%8B%E5%BC%95%E3%81%8D20260525.pdf), printed p4, matches the relevant pages of the [municipal copy](https://www.city.tama.lg.jp/_res/projects/default_project/_page_/001/003/813/20206tebiki.pdf), visually checked: after payment, self-cancellation starts at80% refund, preceding month's days1-15; then50% through three days before; none from two days before. Weather nonuse or other reasons outside the user's responsibility allow100% within five years after the approved time, but **no refund after30minutes or more of use**. This is not an automatic forecast-based refund.
- Tama changes are once, through seven days before, with same-condition provisional slots; not same-day/same-time moves. Paper approval/detail statement is required at the gym/budokan/pool counters. Online payments still refund in cash at counter; statement download deadline is use day, no reissue if never downloaded. Renkoji lighting also requires coins or coin-receipt evidence.

## Rechecks And Holds

[Nerima common tariff](https://www.city.nerima.tokyo.jp/kankomoyoshi/sports/riyou/shisetushiyouryou.html) was read live with full tables. The following seven existing records retain their original structured entries and source dates; no duplicate update is appended. The recheck below separates 3h and2h amounts and does not combine full, half or quarter areas:

| Record | Rechecked competition-hall amounts (3h / 2h) |
| --- | --- |
| `tokyo-sports-007`, General gym | Full13,200/8,800; half6,600/4,400 |
| `tokyo-sports-008`, Hikarigaoka | Full13,200/8,800; half6,600/4,400; quarter3,300/2,200 |
| `tokyo-sports-009`, Nakamura-minami | Arena full9,000/6,000; half4,500/3,000 |
| `tokyo-sports-010`, Kamishakujii | Full9,000/6,000; half4,500/3,000 |
| `tokyo-venue-6b68c4cd3cfa`, Oizumi-gakuen | Full9,600/6,400; half4,800/3,200 |
| `tokyo-venue-31d116cdad30`, Heiwadai | Full9,300/6,200; half4,800/3,200 |
| `tokyo-venue-d69535c31bb2`, Sakuradai | Competition hall4,800/3,200 |

The normal 3h sessions are09-12,12:30-15:30,18:30-21:30;16-18 is2h. Personal admission, whole-day use, pools, meeting rooms, equipment and reductions are excluded. Earlier cancellation records are preserved, not inferred anew from fee tables.

- `tokyo-sports-025`, North ground rugby: [current linked rugby booking guide](https://www.city.kita.lg.jp/culture-tourism-sports/sports/1010385/1010387/1010432/1010434.html) names Toyoshima-gochome Green Sports Plaza as its target, not the legacy North-ground identity. Do not transfer its rates or cancellation terms to a different facility. Unknown amount remains unknown.
- `tokyo-venue-205d87234dd3`, Fuchu Asahi: [city facility](https://www.city.fuchu.tokyo.jp/shisetu/supotu/sakka/asahi.html) limits the grass field/club room to qualifying official football competitions; ordinary public use unavailable. Multipurpose-room or meeting-room charges are not field hire. Existing cancellation policy remains unchanged; no guessed price or free amount.

## Verification

All **332** venue/current-contact regression tests passed, covering same-unit bounds, eligibility, Narahara's exception, lighting units, delayed penalties, weather refunds, exact history/contact preservation and idempotence. Four native Chrome desktop/mobile scenarios passed without horizontal overflow, broken images, page errors or request failures. Screenshots were visually checked and the isolated preview stopped. Exact main/Render Live/bounded production results are retained in private release evidence after checks; no successful push alone is treated as deployment completion.
