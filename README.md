# Who made the September payments?

[Case study PDF](case-study.pdf) · [Investigation](report.md) · [Decisions for all 21 payments](appendix.md)

## Run the checks

From this directory, use Python 3 (tested on 3.11) with the standard library.

```sh
python analysis.py
python -m unittest -v
```

To try another transaction, copy `transactions.csv` to `trial.csv`, keep the header and run `python analysis.py trial.csv`. Customer names must match `customers.csv`. Amounts are positive whole VND and all times are GMT+7.

## What should I see?

- The timeline compares each payment with the previous one for that customer. Distance uses the Haversine formula with a radius of 6,371 km. Divide by elapsed hours to get km/h. A dash means the calculation is unavailable.
- Latitude fails on #7, so neither adjacent trip has a speed. The invalid IPv4 address on #9 leaves its distance intact. Two device ID formats appear in the sample. An unfamiliar format prompts a check.
- Unreadable timestamps appear last and do not enter the timeline. Equal times keep file order with no speed between them.
- [The SQLite query](devices.sql) runs in memory. It finds one ID used by two customers. IDs are compared as strings after trimming spaces. A shared ID alone cannot identify a person.

The report uses the whole September extract unless it specifies an earlier cutoff. The verdicts are provisional judgments.

## Try the payment signal

Run `python burst.py`. At 20 minutes, #17–19 explain the alert on #20. At 18 minutes, #17 falls outside the window. The script skips all copies of duplicate IDs across the file, so a later duplicate can change earlier results.

Append this example to `trial.csv` and run `python burst.py trial.csv`. The 18-minute window now catches #20.

```csv
22,Lan,2020-09-19 20:43,20000,Steam,38.897300,-77.037500,156.33.242.11,A8:20:66:58:8D:41
```

Part 3 describes a proposed agent. No API key or live model is needed.
