"""Look for small payments followed by a large one on the same account and device."""

import sys
from collections import Counter
from datetime import timedelta

from analysis import HERE, parse_time, read_csv


def find_bursts(rows, minutes=20, small=20_000, large=1_000_000):
    """Return each alert ID with the small payments that explain it."""
    window = timedelta(minutes=minutes)
    history = {}
    flags = {}

    for time, key, amount, tx in sorted(valid_payments(rows)):
        if 0 < amount <= small:
            history.setdefault(key, []).append((time, tx))
        elif amount >= large:
            recent = [payment for t, payment in history.get(key, [])
                      if time - window <= t < time]
            if len(recent) >= 3:
                flags[tx] = recent
    return flags


def valid_payments(rows):
    """Skip ambiguous IDs and rows missing fields needed by the rule."""
    rows = list(rows)
    counts = Counter(row["id"].strip() for row in rows)
    for row in rows:
        tx = row["id"].strip()
        if not (tx.isascii() and tx.isdigit()) or int(tx) <= 0 or counts[tx] > 1:
            continue  # Duplicate IDs make the evidence ambiguous.
        key = (row["customer"].strip(), row["device"].strip())
        if not all(key):
            continue
        time = parse_time(row["time"])
        amount = row["amount"].strip()
        if time is None or not (amount.isascii() and amount.isdigit()):
            continue
        yield time, key, int(amount), tx


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else HERE / "transactions.csv"
    rows = read_csv(path)
    for minutes in (18, 19, 20):
        print(f"{minutes} min: {find_bursts(rows, minutes)}")
