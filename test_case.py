"""Replay the September extract, then change one fact at a time."""
import unittest
from datetime import datetime, timedelta

from analysis import HERE, check_timelines, read_csv, shared_devices
from burst import find_bursts


class SeptemberTest(unittest.TestCase):
    def setUp(self):
        self.rows = read_csv(HERE / "transactions.csv")
        self.names = {r["customer"] for r in read_csv(HERE / "customers.csv")}

    def test_september_burst(self):
        self.assertEqual(find_bursts(self.rows, 15), {})
        for minutes in (20, 30):
            self.assertEqual(find_bursts(self.rows, minutes), {"20": ["17", "18", "19"]})

    def test_device_history_before_20(self):
        payment = next(r for r in self.rows if r["id"] == "20")
        earlier = sorted(
            (r for r in self.rows if r["device"] == payment["device"]
             and r["time"] < payment["time"]),
            key=lambda r: r["time"],
        )
        self.assertEqual([r["id"] for r in earlier], ["2", "17", "18", "19", "8"])
        last = earlier[-1]
        self.assertEqual((last["customer"], payment["customer"]), ("Thao", "Lan"))
        gap = datetime.fromisoformat(payment["time"]) - datetime.fromisoformat(last["time"])
        self.assertEqual(gap, timedelta(minutes=8))
        self.assertEqual(last["ip"], "156.33.242.9")
        self.assertEqual(payment["ip"], "156.33.242.12")

    def test_where_the_window_starts(self):
        # The first Steam payment was 19 minutes before Apple.
        self.assertEqual(find_bursts(self.rows, 18), {})
        self.assertEqual(find_bursts(self.rows, 19), {"20": ["17", "18", "19"]})

    def test_remove_location(self):
        for row in self.rows:
            row["latitude"] = row["longitude"] = ""
        links = shared_devices(self.rows)
        self.assertEqual(len(links), 1)
        device, count, names = links[0]
        self.assertEqual((device, count), ("A8:20:66:58:8D:41", 2))
        self.assertEqual(set(names.split(",")), {"Lan", "Thao"})
        self.assertIn("20", find_bursts(self.rows))

    def test_insert_payment_between_19_and_20(self):
        steam = next(r for r in self.rows if r["id"] == "19")
        self.rows.append(dict(steam, id="22", time="2020-09-19 20:43"))
        result = check_timelines(self.rows, self.names)
        previous = {r["id"]: r["prev_id"] for r in result}
        self.assertEqual((previous["22"], previous["20"]), ("19", "22"))
        self.assertEqual(find_bursts(self.rows, 15), {})
        self.assertEqual(find_bursts(self.rows, 17), {"20": ["18", "19", "22"]})
