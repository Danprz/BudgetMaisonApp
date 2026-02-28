from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.db import get_connection, migrate, resolve_db_path
from app.services import (
    DEFAULT_EXPENSE_CATEGORIES,
    create_expense,
    create_income_entry,
    create_pocket,
    create_wealth_entry,
)

PERSON_NAMES = ["Daniel", "Virginia", "Aude"]


def reset_data(conn: sqlite3.Connection) -> None:
    tables = [
        "expense_shares",
        "expenses",
        "expense_categories",
        "income_entries",
        "wealth_entries",
        "pockets",
        "liabilities",
        "persons",
    ]
    for table in tables:
        conn.execute(f"DELETE FROM {table}")
    conn.execute(
        "DELETE FROM sqlite_sequence WHERE name IN ('persons', 'expenses', 'expense_shares', 'expense_categories', 'income_entries', 'pockets', 'wealth_entries', 'liabilities')"
    )


def insert_persons(conn: sqlite3.Connection) -> dict[str, int]:
    for name in PERSON_NAMES:
        conn.execute("INSERT INTO persons (name) VALUES (?)", (name,))
    rows = conn.execute("SELECT id, name FROM persons ORDER BY id").fetchall()
    return {row["name"]: row["id"] for row in rows}


def seed_expense_categories(conn: sqlite3.Connection) -> None:
    for category in DEFAULT_EXPENSE_CATEGORIES:
        conn.execute("INSERT OR IGNORE INTO expense_categories (name) VALUES (?)", (category,))


def seed_expenses(conn: sqlite3.Connection, person_ids: dict[str, int]) -> None:
    daniel = person_ids["Daniel"]
    virginia = person_ids["Virginia"]
    aude = person_ids["Aude"]

    expenses = [
        {
            "expense_date": "2025-09-05",
            "amount_cents": 9_500,
            "category": "casa",
            "expense_type": "shared",
            "paid_by_person_id": daniel,
            "split_method": "equal",
            "description": "Suministros del hogar",
        },
        {
            "expense_date": "2025-10-10",
            "amount_cents": 11_200,
            "category": "comida",
            "expense_type": "shared",
            "paid_by_person_id": virginia,
            "split_method": "equal",
            "description": "Compra mensual supermercado",
        },
        {
            "expense_date": "2025-10-14",
            "amount_cents": 4_500,
            "category": "ocio",
            "expense_type": "individual",
            "paid_by_person_id": daniel,
            "assigned_person_id": daniel,
            "description": "Deporte y ocio",
        },
        {
            "expense_date": "2025-11-03",
            "amount_cents": 8_900,
            "category": "transporte",
            "expense_type": "shared",
            "paid_by_person_id": daniel,
            "split_method": "custom_percent",
            "description": "Abono transporte familiar",
            "shares": [
                {"person_id": daniel, "share_bps": 5_000},
                {"person_id": virginia, "share_bps": 2_500},
                {"person_id": aude, "share_bps": 2_500},
            ],
        },
        {
            "expense_date": "2025-11-22",
            "amount_cents": 2_300,
            "category": "salud",
            "expense_type": "individual",
            "paid_by_person_id": virginia,
            "assigned_person_id": virginia,
            "description": "Farmacia",
        },
        {
            "expense_date": "2025-12-01",
            "amount_cents": 18_000,
            "category": "casa",
            "expense_type": "shared",
            "paid_by_person_id": aude,
            "split_method": "custom_fixed",
            "description": "Seguro anual de vivienda",
            "shares": [
                {"person_id": daniel, "fixed_cents": 9_000},
                {"person_id": virginia, "fixed_cents": 4_500},
                {"person_id": aude, "fixed_cents": 4_500},
            ],
        },
        {
            "expense_date": "2025-12-17",
            "amount_cents": 3_200,
            "category": "educacion",
            "expense_type": "individual",
            "paid_by_person_id": aude,
            "assigned_person_id": aude,
            "description": "Curso online",
        },
        {
            "expense_date": "2026-01-08",
            "amount_cents": 7_600,
            "category": "casa",
            "expense_type": "shared",
            "paid_by_person_id": aude,
            "split_method": "equal",
            "description": "Mantenimiento hogar",
        },
        {
            "expense_date": "2026-01-20",
            "amount_cents": 2_200,
            "category": "transporte",
            "expense_type": "individual",
            "paid_by_person_id": aude,
            "assigned_person_id": aude,
            "description": "Taxi",
        },
        {
            "expense_date": "2026-02-03",
            "amount_cents": 12_950,
            "category": "comida",
            "expense_type": "shared",
            "paid_by_person_id": virginia,
            "split_method": "equal",
            "description": "Compra quincenal",
        },
        {
            "expense_date": "2026-02-07",
            "amount_cents": 4_800,
            "category": "transporte",
            "expense_type": "shared",
            "paid_by_person_id": daniel,
            "split_method": "custom_percent",
            "description": "Gasolina y peajes",
            "shares": [
                {"person_id": daniel, "share_bps": 5_000},
                {"person_id": virginia, "share_bps": 2_500},
                {"person_id": aude, "share_bps": 2_500},
            ],
        },
        {
            "expense_date": "2026-02-10",
            "amount_cents": 3_599,
            "category": "ocio",
            "expense_type": "individual",
            "paid_by_person_id": daniel,
            "assigned_person_id": daniel,
            "description": "Concierto",
        },
        {
            "expense_date": "2026-02-15",
            "amount_cents": 1_200,
            "category": "salud",
            "expense_type": "individual",
            "paid_by_person_id": virginia,
            "assigned_person_id": virginia,
            "description": "Chequeo médico",
        },
    ]

    for expense in expenses:
        create_expense(conn, expense)


def seed_wealth(conn: sqlite3.Connection, person_ids: dict[str, int]) -> None:
    daniel = person_ids["Daniel"]
    virginia = person_ids["Virginia"]
    aude = person_ids["Aude"]

    pockets = [
        {
            "name": "Crypto Hogar",
            "category": "crypto",
            "owner_type": "household",
            "notes": "Wallet familiar",
        },
        {
            "name": "Bolsa Hogar",
            "category": "stocks",
            "owner_type": "household",
            "notes": "ETF global",
        },
        {
            "name": "Fondo Emergencia",
            "category": "emergency",
            "owner_type": "household",
            "notes": "Cuenta ahorro",
        },
        {
            "name": "Inmobiliaria Hogar",
            "category": "real_estate",
            "owner_type": "household",
            "notes": "Vivienda principal",
        },
        {
            "name": "Cash Daniel",
            "category": "cash",
            "owner_type": "person",
            "owner_person_id": daniel,
            "notes": "Cuenta corriente",
        },
        {
            "name": "Bolsa Virginia",
            "category": "stocks",
            "owner_type": "person",
            "owner_person_id": virginia,
            "notes": "Broker personal",
        },
        {
            "name": "Ahorro Aude",
            "category": "cash",
            "owner_type": "person",
            "owner_person_id": aude,
            "notes": "Ahorro personal",
        },
    ]

    pocket_ids: dict[str, int] = {}
    for pocket in pockets:
        created = create_pocket(conn, pocket)
        pocket_ids[created["name"]] = created["id"]

    entries = [
        # Crypto hogar
        {
            "pocket": "Crypto Hogar",
            "entry_date": "2025-09-30",
            "entry_kind": "snapshot",
            "amount_cents": 1_200_000,
            "description": "Valor cierre Q3",
        },
        {
            "pocket": "Crypto Hogar",
            "entry_date": "2025-11-30",
            "entry_kind": "snapshot",
            "amount_cents": 1_400_000,
            "description": "Revalorización",
        },
        {
            "pocket": "Crypto Hogar",
            "entry_date": "2026-01-31",
            "entry_kind": "snapshot",
            "amount_cents": 1_550_000,
            "description": "Cierre enero",
        },
        {
            "pocket": "Crypto Hogar",
            "entry_date": "2026-02-15",
            "entry_kind": "transaction",
            "amount_cents": 80_000,
            "description": "Aporte mensual",
        },
        # Bolsa hogar
        {
            "pocket": "Bolsa Hogar",
            "entry_date": "2025-09-30",
            "entry_kind": "snapshot",
            "amount_cents": 3_500_000,
            "description": "Cierre Q3",
        },
        {
            "pocket": "Bolsa Hogar",
            "entry_date": "2025-12-31",
            "entry_kind": "snapshot",
            "amount_cents": 3_650_000,
            "description": "Cierre anual",
        },
        {
            "pocket": "Bolsa Hogar",
            "entry_date": "2026-02-05",
            "entry_kind": "transaction",
            "amount_cents": -50_000,
            "description": "Retiro parcial",
        },
        # Emergencia
        {
            "pocket": "Fondo Emergencia",
            "entry_date": "2025-09-30",
            "entry_kind": "snapshot",
            "amount_cents": 900_000,
            "description": "Cierre Q3",
        },
        {
            "pocket": "Fondo Emergencia",
            "entry_date": "2026-01-15",
            "entry_kind": "transaction",
            "amount_cents": 100_000,
            "description": "Aporte seguridad",
        },
        # Inmobiliaria
        {
            "pocket": "Inmobiliaria Hogar",
            "entry_date": "2025-09-30",
            "entry_kind": "snapshot",
            "amount_cents": 25_000_000,
            "description": "Tasación inicial",
        },
        {
            "pocket": "Inmobiliaria Hogar",
            "entry_date": "2026-01-31",
            "entry_kind": "snapshot",
            "amount_cents": 25_600_000,
            "description": "Tasación enero",
        },
        # Personal Daniel
        {
            "pocket": "Cash Daniel",
            "entry_date": "2025-09-30",
            "entry_kind": "snapshot",
            "amount_cents": 220_000,
            "description": "Saldo septiembre",
        },
        {
            "pocket": "Cash Daniel",
            "entry_date": "2026-02-01",
            "entry_kind": "transaction",
            "amount_cents": 20_000,
            "description": "Aporte nómina",
        },
        # Personal Virginia
        {
            "pocket": "Bolsa Virginia",
            "entry_date": "2025-09-30",
            "entry_kind": "snapshot",
            "amount_cents": 480_000,
            "description": "Snapshot Q3",
        },
        {
            "pocket": "Bolsa Virginia",
            "entry_date": "2026-01-31",
            "entry_kind": "snapshot",
            "amount_cents": 510_000,
            "description": "Snapshot enero",
        },
        # Personal Aude
        {
            "pocket": "Ahorro Aude",
            "entry_date": "2025-09-30",
            "entry_kind": "snapshot",
            "amount_cents": 150_000,
            "description": "Saldo inicial",
        },
        {
            "pocket": "Ahorro Aude",
            "entry_date": "2026-02-10",
            "entry_kind": "transaction",
            "amount_cents": 12_000,
            "description": "Aporte extra",
        },
    ]

    for entry in entries:
        payload = {
            "pocket_id": pocket_ids[entry["pocket"]],
            "entry_date": entry["entry_date"],
            "entry_kind": entry["entry_kind"],
            "amount_cents": entry["amount_cents"],
            "description": entry["description"],
        }
        create_wealth_entry(conn, payload)


def seed_incomes(conn: sqlite3.Connection, person_ids: dict[str, int]) -> None:
    daniel = person_ids["Daniel"]
    virginia = person_ids["Virginia"]
    aude = person_ids["Aude"]
    incomes = [
        {"income_date": "2025-12-01", "amount_cents": 320_000, "category": "salary", "received_by_person_id": daniel, "source": "Entreprise A", "description": "Salaire Daniel"},
        {"income_date": "2025-12-01", "amount_cents": 280_000, "category": "salary", "received_by_person_id": virginia, "source": "Entreprise B", "description": "Salaire Virginia"},
        {"income_date": "2025-12-01", "amount_cents": 210_000, "category": "salary", "received_by_person_id": aude, "source": "Entreprise C", "description": "Salaire Aude"},
        {"income_date": "2026-01-01", "amount_cents": 320_000, "category": "salary", "received_by_person_id": daniel, "source": "Entreprise A", "description": "Salaire Daniel"},
        {"income_date": "2026-01-01", "amount_cents": 280_000, "category": "salary", "received_by_person_id": virginia, "source": "Entreprise B", "description": "Salaire Virginia"},
        {"income_date": "2026-01-01", "amount_cents": 210_000, "category": "salary", "received_by_person_id": aude, "source": "Entreprise C", "description": "Salaire Aude"},
        {"income_date": "2026-02-01", "amount_cents": 320_000, "category": "salary", "received_by_person_id": daniel, "source": "Entreprise A", "description": "Salaire Daniel"},
        {"income_date": "2026-02-01", "amount_cents": 280_000, "category": "salary", "received_by_person_id": virginia, "source": "Entreprise B", "description": "Salaire Virginia"},
        {"income_date": "2026-02-01", "amount_cents": 210_000, "category": "salary", "received_by_person_id": aude, "source": "Entreprise C", "description": "Salaire Aude"},
    ]
    for income in incomes:
        create_income_entry(conn, income)


def main() -> None:
    db_path = resolve_db_path("data/budget_maison.db")
    migrate(db_path)
    with get_connection(db_path) as conn:
        reset_data(conn)
        seed_expense_categories(conn)
        person_ids = insert_persons(conn)
        seed_expenses(conn, person_ids)
        seed_incomes(conn, person_ids)
        seed_wealth(conn, person_ids)

        categories_count = conn.execute(
            "SELECT COUNT(*) AS count FROM expense_categories"
        ).fetchone()["count"]
        expenses_count = conn.execute("SELECT COUNT(*) AS count FROM expenses").fetchone()["count"]
        incomes_count = conn.execute("SELECT COUNT(*) AS count FROM income_entries").fetchone()["count"]
        pockets_count = conn.execute("SELECT COUNT(*) AS count FROM pockets").fetchone()["count"]
        entries_count = conn.execute("SELECT COUNT(*) AS count FROM wealth_entries").fetchone()["count"]

    print("Seed completed:")
    print("- Persons: Daniel, Virginia, Aude")
    print(f"- Expense categories: {categories_count}")
    print(f"- Expenses: {expenses_count}")
    print(f"- Incomes: {incomes_count}")
    print(f"- Pockets: {pockets_count}")
    print(f"- Wealth entries: {entries_count}")
    print(f"Database: {db_path}")


if __name__ == "__main__":
    main()
