"""Check September payments and compare consecutive records in GMT+7."""

import csv
import math
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from ipaddress import IPv4Address
from pathlib import Path

HERE = Path(__file__).resolve().parent
TIME_FORMAT = "%Y-%m-%d %H:%M"


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, restval=""))


def parse_time(text):
    try:
        return datetime.strptime(text.strip(), TIME_FORMAT)
    except ValueError:
        return None


def validate_basic(row, customers, id_counts):
    """Validate ID, customer, timestamp format, positive integer amount, and non-empty vendor."""
    issues = []

    tx_id = row["id"].strip()
    if not (tx_id.isascii() and tx_id.isdigit()) or int(tx_id) <= 0 or id_counts[tx_id] > 1:
        issues.append("id")

    customer = row["customer"].strip()
    if customer not in customers:
        issues.append("customer")

    timestamp = parse_time(row["time"])
    if timestamp is None:
        issues.append("time")

    amount_text = row["amount"].strip()
    if not (amount_text.isascii() and amount_text.isdigit()) or int(amount_text) <= 0:
        issues.append("amount")

    if not row["vendor"].strip():
        issues.append("vendor")

    return timestamp, issues


def check_location(row, issues):
    coordinates = []
    for field, limit in (("latitude", 90), ("longitude", 180)):
        try:
            value = float(row[field])
        except ValueError:
            value = math.nan
        if -limit <= value <= limit:
            coordinates.append(value)
        else:
            issues.append(field)
    return coordinates if len(coordinates) == 2 else None


def distance_km(start, end):
    """Haversine distance on a sphere with mean radius 6,371 km."""
    lat1, lon1 = map(math.radians, start)
    lat2, lon2 = map(math.radians, end)
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.asin(math.sqrt(min(1, h)))


def check_timelines(rows, customers):
    """Sort transactions per customer by GMT+7 time and compute time gaps."""
    id_counts = Counter(row["id"].strip() for row in rows)
    grouped = {}

    for index, row in enumerate(rows):
        timestamp, issues = validate_basic(row, customers, id_counts)
        try:
            IPv4Address(row["ip"].strip())
        except ValueError:
            issues.append("ip")

        # These are the two ID shapes in the extract. Other shapes need review.
        device = row["device"].strip()
        mac = r"([0-9a-f]{2}:){5}[0-9a-f]{2}"
        uuid = r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}"
        if not re.fullmatch(mac + "|" + uuid, device, re.I):
            issues.append("device format")
        customer = row["customer"].strip()
        grouped.setdefault(customer, []).append((timestamp, index, row, issues))

    results = []
    for customer, entries in grouped.items():
        # Valid timestamps first in chronological order; invalid ones at the end.
        ordered = sorted(entries, key=lambda item: (item[0] is None, item[0] or datetime.max, item[1]))
        prev_time = None
        prev_id = None
        prev_point = None

        for timestamp, _, row, issues in ordered:
            gap_minutes = None
            linked_prev = None
            point = check_location(row, issues)
            km = speed = None

            if timestamp is not None and prev_time is not None and customer in customers:
                linked_prev = prev_id
                gap_minutes = (timestamp - prev_time).total_seconds() / 60
                if gap_minutes == 0:
                    issues.append("time_tie")
                if point and prev_point:
                    km = distance_km(prev_point, point)
                    if gap_minutes > 0:
                        speed = km * 60 / gap_minutes

            results.append(
                {
                    "id": row["id"].strip(),
                    "customer": customer,
                    "time": row["time"].strip(),
                    "amount": row["amount"].strip(),
                    "vendor": row["vendor"].strip(),
                    "prev_id": linked_prev,
                    "gap_minutes": gap_minutes,
                    "distance_km": km,
                    "speed_kmh": speed,
                    "issues": issues,
                }
            )

            if timestamp is not None:
                prev_time = timestamp
                prev_id = row["id"].strip()
                prev_point = point  # Keep the previous row even if its position is missing.

    return results


def shared_devices(rows):
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE transactions (device TEXT, customer TEXT)")
        db.executemany("INSERT INTO transactions VALUES (:device, :customer)", rows)
        return db.execute((HERE / "devices.sql").read_text(encoding="utf8")).fetchall()


def format_gap(gap_minutes):
    if gap_minutes is None:
        return "-"
    total_minutes = round(gap_minutes)
    if total_minutes < 120:
        return f"{total_minutes}m"
    hours, mins = divmod(total_minutes, 60)
    return f"{hours}h {mins:02d}m"


if __name__ == "__main__":
    tx_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "transactions.csv"
    customers_path = HERE / "customers.csv"

    rows = read_csv(tx_path)
    customers = {row["customer"].strip() for row in read_csv(customers_path)}

    print(f"{'ID':>3}  {'Customer':<8}  {'Time (GMT+7)':<16}  {'Amount':>9}  {'Vendor':<17}  {'Prev':>4}  {'Gap':>8}  {'km':>9}  {'km/h':>8}  Issues")
    for item in check_timelines(rows, customers):
        prev_label = item["prev_id"] or ("?" if item["gap_minutes"] is not None else "-")
        issues_label = ", ".join(item["issues"])
        km = "-" if item["distance_km"] is None else f"{item['distance_km']:.2f}"
        speed = "-" if item["speed_kmh"] is None else f"{item['speed_kmh']:.2f}"
        print(
            f"{item['id']:>3}  {item['customer']:<8}  {item['time']:<16}  "
            f"{item['amount']:>9}  {item['vendor']:<17}  {prev_label:>4}  "
            f"{format_gap(item['gap_minutes']):>8}  {km:>9}  {speed:>8}  {issues_label}"
        )
    print("Shared device | customers | names")
    for device, count, names in shared_devices(rows):
        print(device, count, names, sep=" | ")
