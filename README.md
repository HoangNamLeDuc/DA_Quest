# Who made the September payments?

[Investigation](report.md) · [Decisions for all 21 payments](appendix.md)

## Run the checks

From this directory, use Python 3.11 with the standard library.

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
