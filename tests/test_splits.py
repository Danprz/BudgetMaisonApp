import unittest

from app.splits import ShareInput, compute_shared_allocation, split_custom_fixed, split_custom_percent, split_equal


class SplitTests(unittest.TestCase):
    def test_split_equal_with_remainder(self):
        allocation = split_equal(100, [1, 2, 3])
        self.assertEqual(allocation, {1: 34, 2: 33, 3: 33})

    def test_split_custom_percent(self):
        allocation = split_custom_percent(10_001, [1, 2, 3], {1: 5000, 2: 2500, 3: 2500})
        self.assertEqual(sum(allocation.values()), 10_001)
        self.assertEqual(allocation[1], 5001)
        self.assertEqual(allocation[2], 2500)
        self.assertEqual(allocation[3], 2500)

    def test_split_custom_fixed(self):
        allocation = split_custom_fixed(900, [1, 2, 3], {1: 500, 2: 200, 3: 200})
        self.assertEqual(allocation, {1: 500, 2: 200, 3: 200})

    def test_compute_shared_allocation_custom_percent(self):
        allocation = compute_shared_allocation(
            12_000,
            [10, 20, 30],
            "custom_percent",
            [
                ShareInput(person_id=10, share_bps=6000),
                ShareInput(person_id=20, share_bps=2000),
                ShareInput(person_id=30, share_bps=2000),
            ],
        )
        self.assertEqual(allocation, {10: 7200, 20: 2400, 30: 2400})

    def test_invalid_custom_percent_raises(self):
        with self.assertRaises(ValueError):
            split_custom_percent(1_000, [1, 2], {1: 5000, 2: 4000})


if __name__ == "__main__":
    unittest.main()
