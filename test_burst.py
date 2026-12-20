import unittest

from burst import find_bursts


class BurstTest(unittest.TestCase):
    def setUp(self):
        # Assume a familiar device and matching IP/GPS countries throughout.
        # Neither A nor B would fire, even on the final payment.
        self.rows = [
            dict(id=str(i), customer="Kim", device="usual", amount=str(amount),
                 time=f"2020-09-01 10:{minute:02d}")
            for i, (minute, amount) in enumerate(
                [(0, 10_000), (2, 10_000), (5, 20_000), (20, 1_000_000)], start=1
            )
        ]

    def test_window_boundary_and_unsorted_rows(self):
        self.assertEqual(find_bursts(reversed(self.rows)), {"4": ["1", "2", "3"]})
        self.assertEqual(find_bursts(self.rows, minutes=19), {})

    def test_cannot_pool_unrelated_or_later_payments(self):
        for change in [dict(device="other"), dict(customer="Bo"), dict(device=""),
                       dict(time="2020-09-01 10:20"), dict(time="2020-09-01 10:21"),
                       dict(amount="0"), dict(amount="20001"), dict(id="0"),
                       dict(time="invalid"), dict(amount="10_000")]:
            with self.subTest(change=change):
                self.assertEqual(find_bursts([dict(self.rows[0], **change)] + self.rows[1:]), {})

    def test_large_payment_required(self):
        self.rows[-1]["amount"] = "999999"
        self.assertEqual(find_bursts(self.rows), {})

    def test_duplicate_payment_cannot_complete_a_burst(self):
        self.rows[1] = self.rows[0]
        self.assertEqual(find_bursts(self.rows), {})
