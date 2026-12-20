# Account Takeover Investigation — GeoTech Case Study

> **Current stage:** Stage 1 (Time-First MVP) — basic data-quality checks and per-customer transaction timelines in GMT+7. Location/IP checks, cross-account SQL, and Part 2 detection rules will be added in subsequent commits.

## Pipeline (Stage 1)

```text
customers.csv + transactions.csv
        |
        v
[1] read_csv()          -- load raw rows without modifying original values
        |
        v
[2] validate_basic()    -- check id, customer, timestamp (GMT+7), amount, vendor
        |
        v
[3] check_timelines()   -- group by customer, sort by time, compute gap_minutes & time_tie
        |
        v
CLI timeline table + unittest verification (7 tests)
```

## Run & Verify Locally

Requires Python 3.11+ (standard library only, no external packages). Run from the `case/` folder:

```powershell
python analysis.py
python -m unittest -v
```

You can also pass a different transactions CSV file:

```powershell
python analysis.py path\to\other_transactions.csv
```

## Example Output (Excerpt: Lan, `#16–#21`)

```text
 ID  Customer  Time (GMT+7)         Amount  Vendor             Prev       Gap  Issues
 16  Lan       2020-09-07 12:20      85000  Circle K              -         -  
 17  Lan       2020-09-19 20:31      10000  Steam                16  296h 11m  
 18  Lan       2020-09-19 20:33      10000  Steam                17        2m  
 19  Lan       2020-09-19 20:36      20000  Steam                18        3m  
 20  Lan       2020-09-19 20:50    4800000  Apple                19       14m  
 21  Lan       2020-09-20 08:15      55000  Highlands Coffee     20   11h 25m  
```

Expected test result: `Ran 7 tests ... OK`.

## Files in Stage 1

- `customers.csv`, `transactions.csv` — original case tables (unedited, preserving source values)
- `analysis.py` — Stage 1 timeline & basic field validation script
- `test_analysis.py` — unit tests for field validation, sorting, time ties, and September time gaps
- `report.md` — Stage 1 working observations and open questions for Stage 2
