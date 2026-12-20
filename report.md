# Working Draft — Stage 1 (Timeline Check)

First pass: load `customers.csv` and `transactions.csv`, verify basic fields (ID, customer, timestamp format, amount, vendor), and look at each customer's transaction timeline in GMT+7 before adding location or cross-account checks.

## Initial Observations from Timestamps

- **All 21 timestamps parse cleanly** under `YYYY-MM-DD HH:MM` (GMT+7), with no duplicate IDs, unknown customers, non-positive amounts, blank vendors, or tied timestamps.
- **Lan (#16–#21):** Strong burst pattern right before the disputed transaction `#20` (Apple, 4,800,000 VND at `2020-09-19 20:50`):
  - `#17` (Steam, 10,000) at `20:31`
  - `#18` (Steam, 10,000) at `20:33` — 2 min later
  - `#19` (Steam, 20,000) at `20:36` — 3 min later
  - `#20` (Apple, 4,800,000) at `20:50` — 14 min later (19 min after `#17`)
  - `#21` (Highlands Coffee, 55,000) at `2020-09-20 08:15` — 11h 25m after `#20`.
- **Thao (#1–#10):** Two relatively tight intervals stand out:
  - `#2` (`2020-09-05 20:40`) -> `#3` (`2020-09-06 05:26`): **8h 46m**
  - `#8` (`2020-09-19 20:42`) -> `#9` (`2020-09-20 09:58`): **13h 16m**
  - Notice also that Thao's `#8` (`2020-09-19 20:42`) occurs **right between** Lan's `#19` (`20:36`) and `#20` (`20:50`).
- **Minh (#11–#15):**
  - `#11` -> `#12`: **11h 55m**; `#12` -> `#13`: **10h 25m**; then multi-day gaps to `#14` and `#15`. Time intervals alone do not show a rapid burst.

## Open Questions for Next Step

1. **Are the coordinates and IPs valid?** Need to check latitude/longitude bounds and IPv4 syntax before trusting any location or distance calculation (visually `#7` has a latitude below `-90` and `#9` has an IP octet above `255`).
2. **Are the 8–14 hour gaps physically plausible?** Need to add straight-line distance between coordinates (using the Haversine formula on Earth's surface) and implied travel speed (`km/h`) to test `#2 -> #3`, `#8 -> #9`, `#11 -> #12`, `#12 -> #13`, and `#20 -> #21`.
3. **Is the timing overlap on Sep 19 (`20:31–20:50`) between Lan and Thao a coincidence?** Need a SQL query to check whether devices (or IPs) are shared across customers.
