import unittest
from datetime import date

from app.networth import compute_net_worth, value_as_of


class NetWorthTests(unittest.TestCase):
    def test_value_as_of_uses_latest_snapshot_plus_transactions(self):
        entries = [
            {"id": 1, "entry_date": "2026-01-10", "entry_kind": "snapshot", "amount_cents": 10_000},
            {"id": 2, "entry_date": "2026-01-20", "entry_kind": "transaction", "amount_cents": 500},
            {"id": 3, "entry_date": "2026-02-02", "entry_kind": "snapshot", "amount_cents": 11_000},
            {"id": 4, "entry_date": "2026-02-05", "entry_kind": "transaction", "amount_cents": -100},
            {"id": 5, "entry_date": "2026-02-15", "entry_kind": "transaction", "amount_cents": 200},
        ]
        as_of = date(2026, 2, 28)
        self.assertEqual(value_as_of(entries, as_of), 11_100)

    def test_compute_household_and_individual_net_worth(self):
        pockets = [
            {
                "id": 1,
                "category": "crypto",
                "owner_type": "household",
                "owner_person_id": None,
                "entries": [{"entry_date": "2026-01-31", "entry_kind": "snapshot", "amount_cents": 100_000}],
            },
            {
                "id": 2,
                "category": "cash",
                "owner_type": "household",
                "owner_person_id": None,
                "entries": [{"entry_date": "2026-02-10", "entry_kind": "transaction", "amount_cents": 20_000}],
            },
            {
                "id": 3,
                "category": "cash",
                "owner_type": "person",
                "owner_person_id": 1,
                "entries": [{"entry_date": "2026-02-01", "entry_kind": "snapshot", "amount_cents": 15_000}],
            },
            {
                "id": 4,
                "category": "stocks",
                "owner_type": "person",
                "owner_person_id": 2,
                "entries": [{"entry_date": "2026-02-01", "entry_kind": "snapshot", "amount_cents": 30_000}],
            },
        ]
        as_of = date(2026, 2, 28)
        person_ids = [1, 2, 3]

        household = compute_net_worth(
            pockets,
            person_ids=person_ids,
            as_of=as_of,
            liabilities_total_cents=9_000,
            target_person_id=None,
        )
        self.assertEqual(household["assets_total_cents"], 165_000)
        self.assertEqual(household["net_worth_cents"], 156_000)

        person_1 = compute_net_worth(
            pockets,
            person_ids=person_ids,
            as_of=as_of,
            liabilities_total_cents=9_000,
            target_person_id=1,
        )
        self.assertEqual(person_1["own_assets_cents"], 15_000)
        # Compartidos: 120_000, reparto igual => 40_000 cada uno.
        self.assertEqual(person_1["shared_assets_share_cents"], 40_000)
        self.assertEqual(person_1["liabilities_share_cents"], 3_000)
        self.assertEqual(person_1["net_worth_cents"], 52_000)


if __name__ == "__main__":
    unittest.main()
