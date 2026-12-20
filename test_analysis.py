import unittest

from analysis import HERE, check_timelines, format_gap, read_csv


def make_row(tx_id, **overrides):
    row = {
        "id": str(tx_id),
        "customer": "Lan",
        "time": f"2020-09-01 10:{tx_id:02d}",
        "amount": "10000",
        "vendor": "Steam",
        "latitude": "21.0285",
        "longitude": "105.8542",
        "ip": "14.162.5.77",
        "device": "D8:BB:2C:71:0E:5A",
    }
    row.update(overrides)
    return row


class TimeMVPTests(unittest.TestCase):
    def test_sorts_unsorted_rows_per_customer(self):
        rows = [
            make_row(2, time="2020-09-01 10:20"),
            make_row(3, customer="Minh", time="2020-09-01 10:15"),
            make_row(1, time="2020-09-01 10:05"),
        ]
        results = {r["id"]: r for r in check_timelines(rows, {"Lan", "Minh"})}
        self.assertIsNone(results["1"]["prev_id"])
        self.assertEqual(results["2"]["prev_id"], "1")
        self.assertEqual(results["2"]["gap_minutes"], 15.0)
        self.assertIsNone(results["3"]["prev_id"])

    def test_invalid_time_is_flagged_and_has_no_gap(self):
        rows = [
            make_row(1, time="2020-09-31 10:00"),
            make_row(2, time="2020-09-01 10:10"),
        ]
        results = {r["id"]: r for r in check_timelines(rows, {"Lan"})}
        self.assertIn("time", results["1"]["issues"])
        self.assertIsNone(results["1"]["gap_minutes"])
        self.assertIsNone(results["2"]["prev_id"])

    def test_duplicate_id_and_unknown_customer_flagged(self):
        rows = [
            make_row(1, customer="Unknown"),
            make_row(1, customer="Lan", time="2020-09-01 10:05"),
        ]
        results = check_timelines(rows, {"Lan"})
        self.assertIn("customer", results[0]["issues"])
        self.assertIn("id", results[0]["issues"])
        self.assertIn("id", results[1]["issues"])

    def test_same_timestamp_flags_time_tie(self):
        rows = [
            make_row(1, time="2020-09-01 10:00"),
            make_row(2, time="2020-09-01 10:00"),
        ]
        results = {r["id"]: r for r in check_timelines(rows, {"Lan"})}
        self.assertEqual(results["2"]["gap_minutes"], 0.0)
        self.assertIn("time_tie", results["2"]["issues"])

    def test_invalid_id_amount_and_vendor_flagged(self):
        rows = [
            make_row(0, amount="0", vendor="   "),
            make_row(2, id="-1", amount="-500", time="2020-09-01 10:05"),
            make_row(3, id="abc", amount="10.5", time="2020-09-01 10:10"),
        ]
        results = check_timelines(rows, {"Lan"})
        self.assertCountEqual(results[0]["issues"], ["id", "amount", "vendor"])
        self.assertCountEqual(results[1]["issues"], ["id", "amount"])
        self.assertCountEqual(results[2]["issues"], ["id", "amount"])

    def test_format_gap_boundaries(self):
        self.assertEqual(format_gap(None), "-")
        self.assertEqual(format_gap(14.0), "14m")
        self.assertEqual(format_gap(119.4), "119m")
        self.assertEqual(format_gap(119.6), "2h 00m")
        self.assertEqual(format_gap(120.0), "2h 00m")
        self.assertEqual(format_gap(179.6), "3h 00m")

    def test_september_extract_time_gaps(self):
        rows = read_csv(HERE / "transactions.csv")
        customers = {r["customer"].strip() for r in read_csv(HERE / "customers.csv")}
        results = {r["id"]: r for r in check_timelines(rows, customers)}
        self.assertEqual(len(results), 21)
        self.assertTrue(all(not r["issues"] for r in results.values()))
        self.assertEqual(results["3"]["gap_minutes"], 526.0)
        self.assertEqual(results["9"]["gap_minutes"], 796.0)
        self.assertEqual(results["12"]["gap_minutes"], 715.0)
        self.assertEqual(results["13"]["gap_minutes"], 625.0)
        self.assertEqual(results["18"]["gap_minutes"], 2.0)
        self.assertEqual(results["19"]["gap_minutes"], 3.0)
        self.assertEqual(results["20"]["gap_minutes"], 14.0)
        self.assertEqual(results["21"]["gap_minutes"], 685.0)


if __name__ == "__main__":
    unittest.main()
