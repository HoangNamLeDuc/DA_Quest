# Who used the device at 20:42?

**Lan disputes #20. Why look eight minutes earlier?** On September 19, the same device ID appears on Thao's account in the middle of Lan's payments.

| GMT+7 | Account | Payment | VND |
|---|---|---|---:|
| 20:31, 20:33, 20:36 | Lan | #17–19 Steam | 40,000 total |
| 20:42 | Thao | #8 Lazada | 2,000,000 |
| 20:50 | Lan | #20 Apple | 4,800,000 |

**What if the map is wrong?** SQL still finds one shared ID, A8:20:66:58:8D:41. The timing makes this a strong Thao–Lan link. I'd ask both about a shared device. Lan named #20. Thao reported several purchases without naming any, so I'm less sure about #8.

**Which looks less plausible, #2 or #3?** Both use IDs different from Thao's usual one. Together they imply 13,362 km in 8 h 46 min. I removed each in turn. Without #2, the average from #1 to #3 drops to 175 km/h. Without #3, #2 to #4 averages 69 km/h. Either removal resolves the conflict. What separates them? A8 links #2 to the later activity on both accounts. #3 is near #8 on the map, but its ID only recurs on Thao's #10. I'd prioritise #2 and ask Thao about both.

**Can I trust each field?** #7's latitude (−92.253425) rules out both adjacent trip estimates. #9's IP (156.33.341.9) is invalid, yet the 1,091 km/h from #8 survives. Neither error changes my call.

**Would I freeze Minh's card?** No. His only link to Thao is weak. #4 and #15 share an IP two days apart, possibly through a VPN. No direct link to Lan. All five payments use his usual ID. His fastest leg averages 509 km/h, plausible for a flight. I'd verify the booking first. We don't know whether #15 came before the freeze.

## Which 300 payments would I review?

| Rule | Precision | Recall | Confirmed cases reviewed |
|---|---:|---:|---:|
| A | 150/1,500 = 10% | 150/200 ≈ 75% | 30 expected in 300 random picks |
| B | 90/250 = 36% | 90/200 ≈ 45% | 90 in 250 reviews |

**Why B first?** I can review all of B but only a fifth of A. I'd run both and fill the last 50 slots from A after removing duplicates. I'd check overlap and switch if A's ranked top 300 consistently beat this mix.

**Are the labels reliable?** Lan reported Apple. Did she recognise Steam? Small charges may go unreported, favouring B because it targets larger payments.

**What could both miss?** A familiar device with matching IP and GPS countries. On the same account and device, flag ≥1 million VND after at least three payments of 1–20,000 VND in 20 minutes. Only #20 triggers. At 18 minutes it disappears. These thresholds need fresh data. A gamer buying an upgrade could trigger it. A fraud ring could wait longer.
