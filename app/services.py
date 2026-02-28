from __future__ import annotations

import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime

from app.db import row_to_dict, rows_to_dicts
from app.networth import compute_net_worth, month_last_day
from app.splits import ShareInput, compute_shared_allocation

DEFAULT_CURRENCY = "EUR"
DEFAULT_EXPENSE_CATEGORIES = [
    "comida",
    "transporte",
    "ocio",
    "casa",
    "salud",
    "educacion",
    "viajes",
    "seguros",
    "otros",
]
DEFAULT_INCOME_CATEGORIES = [
    "salary",
    "bonus",
    "freelance",
    "rental",
    "allowance",
    "other",
]
POCKET_CATEGORIES = ["crypto", "stocks", "emergency", "real_estate", "cash"]


class ValidationError(ValueError):
    pass


@dataclass
class MonthRange:
    month: str
    start_date: date
    end_date: date


def _parse_iso_date(value: str, field: str) -> date:
    try:
        return date.fromisoformat(value)
    except Exception as exc:  # pragma: no cover
        raise ValidationError(f"{field} doit avoir le format YYYY-MM-DD") from exc


def parse_month(month: str) -> MonthRange:
    try:
        year_str, month_str = month.split("-")
        start = date(int(year_str), int(month_str), 1)
    except Exception as exc:
        raise ValidationError("month doit avoir le format YYYY-MM") from exc
    end = month_last_day(month)
    return MonthRange(month=month, start_date=start, end_date=end)


def ensure_person_exists(conn: sqlite3.Connection, person_id: int) -> None:
    row = conn.execute("SELECT id FROM persons WHERE id = ?", (person_id,)).fetchone()
    if row is None:
        raise ValidationError(f"personne avec id {person_id} introuvable")


def list_persons(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute("SELECT id, name FROM persons ORDER BY id").fetchall()
    return rows_to_dicts(rows)


def get_person_ids(conn: sqlite3.Connection) -> list[int]:
    return [row["id"] for row in conn.execute("SELECT id FROM persons ORDER BY id").fetchall()]


def _table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
        (table_name,),
    ).fetchone()
    return row is not None


def list_categories(conn: sqlite3.Connection) -> list[str]:
    if _table_exists(conn, "expense_categories"):
        return [
            row["name"]
            for row in conn.execute("SELECT name FROM expense_categories ORDER BY name").fetchall()
        ]
    existing = [
        row["category"]
        for row in conn.execute(
            "SELECT DISTINCT category FROM expenses WHERE category <> '' ORDER BY category"
        ).fetchall()
    ]
    merged = sorted(set(DEFAULT_EXPENSE_CATEGORIES + existing))
    return merged


def list_income_categories(conn: sqlite3.Connection) -> list[str]:
    existing = [
        row["category"]
        for row in conn.execute(
            "SELECT DISTINCT category FROM income_entries WHERE category <> '' ORDER BY category"
        ).fetchall()
    ]
    merged = sorted(set(DEFAULT_INCOME_CATEGORIES + existing))
    return merged


def list_expense_categories(conn: sqlite3.Connection) -> list[dict]:
    if _table_exists(conn, "expense_categories"):
        rows = conn.execute("SELECT id, name FROM expense_categories ORDER BY name, id").fetchall()
        return rows_to_dicts(rows)
    # Fallback de compatibilite (avant migration 003).
    return [
        {"id": index + 1, "name": name, "is_locked": True}
        for index, name in enumerate(list_categories(conn))
    ]


def _parse_int(value: object, field: str) -> int:
    try:
        return int(value)
    except Exception as exc:
        raise ValidationError(f"{field} doit etre un entier") from exc


def _optional_text(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _normalize_expense_category_name(value: object) -> str:
    name = _optional_text(value)
    if not name:
        raise ValidationError("name est obligatoire")
    if len(name) > 80:
        raise ValidationError("name est trop long (max 80 caracteres)")
    return name


def _ensure_expense_categories_table(conn: sqlite3.Connection) -> None:
    if not _table_exists(conn, "expense_categories"):
        raise ValidationError("module categories non initialise. executez d'abord make migrate")


def _expense_category_exists(conn: sqlite3.Connection, category: str) -> bool:
    if not _table_exists(conn, "expense_categories"):
        # Compatibilite temporaire si la migration n'a pas encore ete executee.
        return True
    row = conn.execute(
        "SELECT id FROM expense_categories WHERE LOWER(name) = LOWER(?)",
        (category,),
    ).fetchone()
    return row is not None


def _resolve_expense_category_name(conn: sqlite3.Connection, category: str) -> str | None:
    if not _table_exists(conn, "expense_categories"):
        return category
    row = conn.execute(
        "SELECT name FROM expense_categories WHERE LOWER(name) = LOWER(?) LIMIT 1",
        (category,),
    ).fetchone()
    if row is None:
        return None
    return row["name"]


def get_expense_category(conn: sqlite3.Connection, category_id: int) -> dict:
    _ensure_expense_categories_table(conn)
    row = conn.execute(
        "SELECT id, name, created_at, updated_at FROM expense_categories WHERE id = ?",
        (category_id,),
    ).fetchone()
    if row is None:
        raise ValidationError("categorie de depense introuvable")
    return row_to_dict(row)


def create_expense_category(conn: sqlite3.Connection, payload: dict) -> dict:
    _ensure_expense_categories_table(conn)
    name = _normalize_expense_category_name(payload.get("name"))
    duplicate = conn.execute(
        "SELECT id FROM expense_categories WHERE LOWER(name) = LOWER(?)",
        (name,),
    ).fetchone()
    if duplicate is not None:
        raise ValidationError("categorie deja existante")
    cursor = conn.execute("INSERT INTO expense_categories (name) VALUES (?)", (name,))
    return get_expense_category(conn, cursor.lastrowid)


def update_expense_category(conn: sqlite3.Connection, category_id: int, payload: dict) -> dict:
    _ensure_expense_categories_table(conn)
    existing = conn.execute(
        "SELECT id, name FROM expense_categories WHERE id = ?",
        (category_id,),
    ).fetchone()
    if existing is None:
        raise ValidationError("categorie de depense introuvable")

    name = _normalize_expense_category_name(payload.get("name"))
    duplicate = conn.execute(
        "SELECT id FROM expense_categories WHERE LOWER(name) = LOWER(?) AND id <> ?",
        (name, category_id),
    ).fetchone()
    if duplicate is not None:
        raise ValidationError("categorie deja existante")
    conn.execute(
        """
        UPDATE expense_categories
        SET name = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (name, category_id),
    )
    if existing["name"] != name:
        conn.execute(
            """
            UPDATE expenses
            SET category = ?, updated_at = CURRENT_TIMESTAMP
            WHERE LOWER(category) = LOWER(?)
            """,
            (name, existing["name"]),
        )
    return get_expense_category(conn, category_id)


def delete_expense_category(conn: sqlite3.Connection, category_id: int) -> None:
    _ensure_expense_categories_table(conn)
    row = conn.execute(
        "SELECT id, name FROM expense_categories WHERE id = ?",
        (category_id,),
    ).fetchone()
    if row is None:
        raise ValidationError("categorie de depense introuvable")

    usage_count = conn.execute(
        "SELECT COUNT(*) AS count FROM expenses WHERE LOWER(category) = LOWER(?)",
        (row["name"],),
    ).fetchone()["count"]
    if usage_count > 0:
        raise ValidationError(
            f"categorie utilisee par {usage_count} depense(s), suppression impossible"
        )

    conn.execute("DELETE FROM expense_categories WHERE id = ?", (category_id,))


def _normalize_expense_payload(conn: sqlite3.Connection, payload: dict) -> dict:
    expense_date = str(payload.get("expense_date", "")).strip()
    _parse_iso_date(expense_date, "expense_date")
    amount_cents = _parse_int(payload.get("amount_cents"), "amount_cents")
    if amount_cents < 0:
        raise ValidationError("amount_cents doit etre >= 0")
    category_raw = str(payload.get("category", "")).strip()
    if not category_raw:
        raise ValidationError("category est obligatoire")
    category = _resolve_expense_category_name(conn, category_raw)
    if not category:
        raise ValidationError("category introuvable. creez-la dans le module categories")
    if not _expense_category_exists(conn, category):
        raise ValidationError("category introuvable. creez-la dans le module categories")

    expense_type = str(payload.get("expense_type", "")).strip()
    if expense_type not in {"shared", "individual"}:
        raise ValidationError("expense_type doit etre shared ou individual")

    paid_by_person_id = _parse_int(payload.get("paid_by_person_id"), "paid_by_person_id")
    ensure_person_exists(conn, paid_by_person_id)

    assigned_person_id = payload.get("assigned_person_id")
    split_method = str(payload.get("split_method", "none")).strip()
    description = str(payload.get("description", "")).strip()
    shares = payload.get("shares") or []
    currency = str(payload.get("currency") or DEFAULT_CURRENCY).upper()

    if expense_type == "individual":
        if assigned_person_id is None:
            raise ValidationError("assigned_person_id est obligatoire pour les depenses individuelles")
        assigned_person_id = _parse_int(assigned_person_id, "assigned_person_id")
        ensure_person_exists(conn, assigned_person_id)
        split_method = "none"
        shares = []
    else:
        assigned_person_id = None
        if split_method not in {"equal", "custom_percent", "custom_fixed"}:
            raise ValidationError(
                "split_method pour shared doit etre equal/custom_percent/custom_fixed"
            )

    share_inputs: list[ShareInput] = []
    if expense_type == "shared" and split_method in {"custom_percent", "custom_fixed"}:
        if not isinstance(shares, list) or not shares:
            raise ValidationError("shares est obligatoire pour custom_percent/custom_fixed")
        for row in shares:
            person_id = _parse_int(row.get("person_id"), "shares.person_id")
            ensure_person_exists(conn, person_id)
            if split_method == "custom_percent":
                share_bps = _parse_int(row.get("share_bps"), "shares.share_bps")
                share_inputs.append(ShareInput(person_id=person_id, share_bps=share_bps))
            else:
                fixed_cents = _parse_int(row.get("fixed_cents"), "shares.fixed_cents")
                share_inputs.append(ShareInput(person_id=person_id, fixed_cents=fixed_cents))

    return {
        "expense_date": expense_date,
        "amount_cents": amount_cents,
        "currency": currency or DEFAULT_CURRENCY,
        "category": category,
        "expense_type": expense_type,
        "paid_by_person_id": paid_by_person_id,
        "assigned_person_id": assigned_person_id,
        "split_method": split_method,
        "description": description,
        "shares": share_inputs,
    }


def _save_expense_shares(
    conn: sqlite3.Connection, expense_id: int, split_method: str, shares: list[ShareInput]
) -> None:
    if split_method not in {"custom_percent", "custom_fixed"}:
        return
    for share in shares:
        conn.execute(
            """
            INSERT INTO expense_shares (expense_id, person_id, share_bps, fixed_cents)
            VALUES (?, ?, ?, ?)
            """,
            (expense_id, share.person_id, share.share_bps, share.fixed_cents),
        )


def create_expense(conn: sqlite3.Connection, payload: dict) -> dict:
    data = _normalize_expense_payload(conn, payload)
    person_ids = get_person_ids(conn)
    if data["expense_type"] == "shared":
        compute_shared_allocation(
            data["amount_cents"], person_ids, data["split_method"], data["shares"]
        )

    cursor = conn.execute(
        """
        INSERT INTO expenses (
            expense_date, amount_cents, currency, category, expense_type,
            paid_by_person_id, assigned_person_id, split_method, description
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["expense_date"],
            data["amount_cents"],
            data["currency"],
            data["category"],
            data["expense_type"],
            data["paid_by_person_id"],
            data["assigned_person_id"],
            data["split_method"],
            data["description"],
        ),
    )
    expense_id = cursor.lastrowid
    _save_expense_shares(conn, expense_id, data["split_method"], data["shares"])
    return get_expense(conn, expense_id)


def update_expense(conn: sqlite3.Connection, expense_id: int, payload: dict) -> dict:
    existing = conn.execute("SELECT id FROM expenses WHERE id = ?", (expense_id,)).fetchone()
    if existing is None:
        raise ValidationError("depense introuvable")
    data = _normalize_expense_payload(conn, payload)
    person_ids = get_person_ids(conn)
    if data["expense_type"] == "shared":
        compute_shared_allocation(
            data["amount_cents"], person_ids, data["split_method"], data["shares"]
        )
    conn.execute(
        """
        UPDATE expenses
        SET expense_date = ?, amount_cents = ?, currency = ?, category = ?,
            expense_type = ?, paid_by_person_id = ?, assigned_person_id = ?,
            split_method = ?, description = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["expense_date"],
            data["amount_cents"],
            data["currency"],
            data["category"],
            data["expense_type"],
            data["paid_by_person_id"],
            data["assigned_person_id"],
            data["split_method"],
            data["description"],
            expense_id,
        ),
    )
    conn.execute("DELETE FROM expense_shares WHERE expense_id = ?", (expense_id,))
    _save_expense_shares(conn, expense_id, data["split_method"], data["shares"])
    return get_expense(conn, expense_id)


def delete_expense(conn: sqlite3.Connection, expense_id: int) -> None:
    cursor = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    if cursor.rowcount == 0:
        raise ValidationError("depense introuvable")


def get_expense_shares(conn: sqlite3.Connection, expense_id: int) -> list[dict]:
    rows = conn.execute(
        """
        SELECT s.id, s.expense_id, s.person_id, p.name AS person_name, s.share_bps, s.fixed_cents
        FROM expense_shares s
        JOIN persons p ON p.id = s.person_id
        WHERE s.expense_id = ?
        ORDER BY s.person_id
        """,
        (expense_id,),
    ).fetchall()
    return rows_to_dicts(rows)


def _expense_allocations_for_row(
    row: sqlite3.Row, share_rows: list[dict], person_ids: list[int]
) -> dict[int, int]:
    amount_cents = row["amount_cents"]
    if row["expense_type"] == "individual":
        assigned = row["assigned_person_id"]
        return {person_id: (amount_cents if person_id == assigned else 0) for person_id in person_ids}
    split_method = row["split_method"]
    inputs = [
        ShareInput(
            person_id=share["person_id"],
            share_bps=share.get("share_bps"),
            fixed_cents=share.get("fixed_cents"),
        )
        for share in share_rows
    ]
    return compute_shared_allocation(amount_cents, person_ids, split_method, inputs)


def get_expense(conn: sqlite3.Connection, expense_id: int) -> dict:
    row = conn.execute(
        """
        SELECT
            e.*,
            paid.name AS paid_by_name,
            assigned.name AS assigned_name
        FROM expenses e
        JOIN persons paid ON paid.id = e.paid_by_person_id
        LEFT JOIN persons assigned ON assigned.id = e.assigned_person_id
        WHERE e.id = ?
        """,
        (expense_id,),
    ).fetchone()
    if row is None:
        raise ValidationError("depense introuvable")
    expense = row_to_dict(row)
    shares = get_expense_shares(conn, expense_id)
    person_ids = get_person_ids(conn)
    allocations = _expense_allocations_for_row(row, shares, person_ids)
    expense["shares"] = shares
    expense["allocations"] = allocations
    return expense


def list_expenses(conn: sqlite3.Connection, filters: dict) -> list[dict]:
    sql = """
        SELECT
            e.*,
            paid.name AS paid_by_name,
            assigned.name AS assigned_name
        FROM expenses e
        JOIN persons paid ON paid.id = e.paid_by_person_id
        LEFT JOIN persons assigned ON assigned.id = e.assigned_person_id
        WHERE 1 = 1
    """
    params: list[object] = []

    month = _optional_text(filters.get("month"))
    if month:
        month_range = parse_month(month)
        sql += " AND e.expense_date BETWEEN ? AND ?"
        params.extend([month_range.start_date.isoformat(), month_range.end_date.isoformat()])
    category = _optional_text(filters.get("category")).lower()
    if category:
        sql += " AND e.category = ?"
        params.append(category)
    expense_type = _optional_text(filters.get("expense_type"))
    if expense_type:
        sql += " AND e.expense_type = ?"
        params.append(expense_type)
    paid_by_person_id = _optional_text(filters.get("paid_by_person_id"))
    if paid_by_person_id:
        sql += " AND e.paid_by_person_id = ?"
        params.append(_parse_int(paid_by_person_id, "paid_by_person_id"))

    sql += " ORDER BY e.expense_date DESC, e.id DESC"
    rows = conn.execute(sql, tuple(params)).fetchall()

    person_ids = get_person_ids(conn)
    output = []
    for row in rows:
        item = row_to_dict(row)
        shares = get_expense_shares(conn, item["id"])
        item["shares"] = shares
        item["allocations"] = _expense_allocations_for_row(row, shares, person_ids)
        output.append(item)
    return output


def _normalize_income_payload(conn: sqlite3.Connection, payload: dict) -> dict:
    income_date = _optional_text(payload.get("income_date"))
    _parse_iso_date(income_date, "income_date")
    amount_cents = _parse_int(payload.get("amount_cents"), "amount_cents")
    if amount_cents < 0:
        raise ValidationError("amount_cents doit etre >= 0")
    category = _optional_text(payload.get("category")).lower()
    if not category:
        raise ValidationError("category est obligatoire")
    received_by_person_id = _parse_int(payload.get("received_by_person_id"), "received_by_person_id")
    ensure_person_exists(conn, received_by_person_id)
    source = _optional_text(payload.get("source"))
    description = _optional_text(payload.get("description"))
    currency = str(payload.get("currency") or DEFAULT_CURRENCY).upper()
    return {
        "income_date": income_date,
        "amount_cents": amount_cents,
        "currency": currency or DEFAULT_CURRENCY,
        "category": category,
        "received_by_person_id": received_by_person_id,
        "source": source,
        "description": description,
    }


def get_income_entry(conn: sqlite3.Connection, income_id: int) -> dict:
    row = conn.execute(
        """
        SELECT
            i.*,
            p.name AS received_by_name
        FROM income_entries i
        JOIN persons p ON p.id = i.received_by_person_id
        WHERE i.id = ?
        """,
        (income_id,),
    ).fetchone()
    if row is None:
        raise ValidationError("entree de revenu introuvable")
    return row_to_dict(row)


def list_income_entries(conn: sqlite3.Connection, filters: dict) -> list[dict]:
    sql = """
        SELECT
            i.*,
            p.name AS received_by_name
        FROM income_entries i
        JOIN persons p ON p.id = i.received_by_person_id
        WHERE 1 = 1
    """
    params: list[object] = []
    month = _optional_text(filters.get("month"))
    if month:
        month_range = parse_month(month)
        sql += " AND i.income_date BETWEEN ? AND ?"
        params.extend([month_range.start_date.isoformat(), month_range.end_date.isoformat()])
    category = _optional_text(filters.get("category")).lower()
    if category:
        sql += " AND i.category = ?"
        params.append(category)
    received_by_person_id = _optional_text(filters.get("received_by_person_id"))
    if received_by_person_id:
        sql += " AND i.received_by_person_id = ?"
        params.append(_parse_int(received_by_person_id, "received_by_person_id"))
    sql += " ORDER BY i.income_date DESC, i.id DESC"
    rows = conn.execute(sql, tuple(params)).fetchall()
    return rows_to_dicts(rows)


def create_income_entry(conn: sqlite3.Connection, payload: dict) -> dict:
    data = _normalize_income_payload(conn, payload)
    cursor = conn.execute(
        """
        INSERT INTO income_entries (
            income_date, amount_cents, currency, category, received_by_person_id, source, description
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["income_date"],
            data["amount_cents"],
            data["currency"],
            data["category"],
            data["received_by_person_id"],
            data["source"],
            data["description"],
        ),
    )
    return get_income_entry(conn, cursor.lastrowid)


def update_income_entry(conn: sqlite3.Connection, income_id: int, payload: dict) -> dict:
    existing = conn.execute("SELECT id FROM income_entries WHERE id = ?", (income_id,)).fetchone()
    if existing is None:
        raise ValidationError("entree de revenu introuvable")
    data = _normalize_income_payload(conn, payload)
    conn.execute(
        """
        UPDATE income_entries
        SET income_date = ?, amount_cents = ?, currency = ?, category = ?,
            received_by_person_id = ?, source = ?, description = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["income_date"],
            data["amount_cents"],
            data["currency"],
            data["category"],
            data["received_by_person_id"],
            data["source"],
            data["description"],
            income_id,
        ),
    )
    return get_income_entry(conn, income_id)


def delete_income_entry(conn: sqlite3.Connection, income_id: int) -> None:
    cursor = conn.execute("DELETE FROM income_entries WHERE id = ?", (income_id,))
    if cursor.rowcount == 0:
        raise ValidationError("entree de revenu introuvable")


def _month_cursor(month: str, periods: int = 6) -> list[str]:
    month_range = parse_month(month)
    cursor = date(month_range.start_date.year, month_range.start_date.month, 1)
    values = []
    for _ in range(periods):
        values.append(cursor.strftime("%Y-%m"))
        if cursor.month == 1:
            cursor = date(cursor.year - 1, 12, 1)
        else:
            cursor = date(cursor.year, cursor.month - 1, 1)
    return list(reversed(values))


def _compute_expense_metrics(
    conn: sqlite3.Connection, month: str, target_person_id: int | None = None
) -> dict:
    expenses = list_expenses(conn, {"month": month})
    household_total = sum(item["amount_cents"] for item in expenses)

    household_breakdown = defaultdict(int)
    for item in expenses:
        household_breakdown[item["category"]] += item["amount_cents"]

    individual_total = None
    individual_breakdown = None
    if target_person_id is not None:
        ensure_person_exists(conn, target_person_id)
        individual_total = 0
        individual_breakdown = defaultdict(int)
        for item in expenses:
            allocated = item["allocations"].get(target_person_id, 0)
            individual_total += allocated
            individual_breakdown[item["category"]] += allocated

    return {
        "household_total_cents": household_total,
        "household_breakdown_cents": dict(household_breakdown),
        "individual_total_cents": individual_total,
        "individual_breakdown_cents": dict(individual_breakdown or {}),
    }


def _compute_income_metrics(
    conn: sqlite3.Connection, month: str, target_person_id: int | None = None
) -> dict:
    household_incomes = list_income_entries(conn, {"month": month})
    household_total = sum(item["amount_cents"] for item in household_incomes)
    household_breakdown = defaultdict(int)
    for item in household_incomes:
        household_breakdown[item["category"]] += item["amount_cents"]

    individual_total = None
    individual_breakdown = None
    if target_person_id is not None:
        ensure_person_exists(conn, target_person_id)
        individual_incomes = list_income_entries(
            conn,
            {"month": month, "received_by_person_id": target_person_id},
        )
        individual_total = sum(item["amount_cents"] for item in individual_incomes)
        individual_breakdown = defaultdict(int)
        for item in individual_incomes:
            individual_breakdown[item["category"]] += item["amount_cents"]

    return {
        "household_total_cents": household_total,
        "household_breakdown_cents": dict(household_breakdown),
        "individual_total_cents": individual_total,
        "individual_breakdown_cents": dict(individual_breakdown or {}),
    }


def _liabilities_total_as_of(conn: sqlite3.Connection, as_of_date: str) -> int:
    row = conn.execute(
        "SELECT COALESCE(SUM(balance_cents), 0) AS total FROM liabilities WHERE as_of_date <= ?",
        (as_of_date,),
    ).fetchone()
    return int(row["total"] if row else 0)


def _get_pockets_with_entries(conn: sqlite3.Connection) -> list[dict]:
    pockets_rows = conn.execute(
        """
        SELECT
            p.*,
            owner.name AS owner_name
        FROM pockets p
        LEFT JOIN persons owner ON owner.id = p.owner_person_id
        ORDER BY p.id
        """
    ).fetchall()

    entries_rows = conn.execute(
        """
        SELECT id, pocket_id, entry_date, entry_kind, amount_cents, description
        FROM wealth_entries
        ORDER BY pocket_id, entry_date, id
        """
    ).fetchall()

    entries_by_pocket: dict[int, list[dict]] = defaultdict(list)
    for row in entries_rows:
        entries_by_pocket[row["pocket_id"]].append(row_to_dict(row))

    pockets: list[dict] = []
    for row in pockets_rows:
        pocket = row_to_dict(row)
        pocket["entries"] = entries_by_pocket.get(pocket["id"], [])
        pockets.append(pocket)
    return pockets


def _compute_net_worth_metrics(
    conn: sqlite3.Connection, month: str, view: str, person_id: int | None
) -> dict:
    month_range = parse_month(month)
    as_of = month_range.end_date
    liabilities = _liabilities_total_as_of(conn, as_of.isoformat())
    person_ids = get_person_ids(conn)
    pockets = _get_pockets_with_entries(conn)

    if view == "individual":
        if person_id is None:
            raise ValidationError("person_id est obligatoire pour la vue individuelle")
        ensure_person_exists(conn, person_id)
        result = compute_net_worth(
            pockets,
            person_ids=person_ids,
            as_of=as_of,
            liabilities_total_cents=liabilities,
            target_person_id=person_id,
        )
    else:
        result = compute_net_worth(
            pockets,
            person_ids=person_ids,
            as_of=as_of,
            liabilities_total_cents=liabilities,
            target_person_id=None,
        )

    distribution = [
        {"category": category, "value_cents": value}
        for category, value in sorted(
            result["distribution_by_category_cents"].items(), key=lambda item: item[1], reverse=True
        )
    ]
    return {**result, "distribution": distribution}


def build_dashboard(
    conn: sqlite3.Connection,
    month: str,
    view: str,
    person_id: int | None = None,
) -> dict:
    if view not in {"household", "individual"}:
        raise ValidationError("view doit etre household ou individual")

    expense_metrics = _compute_expense_metrics(
        conn, month=month, target_person_id=person_id if view == "individual" else None
    )
    income_metrics = _compute_income_metrics(
        conn, month=month, target_person_id=person_id if view == "individual" else None
    )
    net_worth_metrics = _compute_net_worth_metrics(conn, month=month, view=view, person_id=person_id)

    selected_expense_breakdown = (
        expense_metrics["individual_breakdown_cents"]
        if view == "individual"
        else expense_metrics["household_breakdown_cents"]
    )
    selected_expense_total = (
        expense_metrics["individual_total_cents"]
        if view == "individual"
        else expense_metrics["household_total_cents"]
    )
    selected_income_breakdown = (
        income_metrics["individual_breakdown_cents"]
        if view == "individual"
        else income_metrics["household_breakdown_cents"]
    )

    expense_trend = []
    income_trend = []
    cashflow_sankey = []
    net_worth_trend = []
    for m in _month_cursor(month, periods=6):
        metrics = _compute_expense_metrics(
            conn, month=m, target_person_id=person_id if view == "individual" else None
        )
        month_income_metrics = _compute_income_metrics(
            conn, month=m, target_person_id=person_id if view == "individual" else None
        )
        selected_expense_value = (
            metrics["individual_total_cents"]
            if view == "individual"
            else metrics["household_total_cents"]
        )
        selected_income_value = (
            month_income_metrics["individual_total_cents"]
            if view == "individual"
            else month_income_metrics["household_total_cents"]
        )
        expense_trend.append(
            {
                "month": m,
                "value_cents": selected_expense_value,
            }
        )
        income_trend.append({"month": m, "value_cents": selected_income_value})
        cashflow_sankey.append(
            {
                "month": m,
                "income_cents": selected_income_value,
                "expense_cents": selected_expense_value,
                "remaining_cents": selected_income_value - selected_expense_value,
            }
        )
        nw_metrics = _compute_net_worth_metrics(conn, month=m, view=view, person_id=person_id)
        net_worth_trend.append({"month": m, "value_cents": nw_metrics["net_worth_cents"]})

    household_month = _compute_expense_metrics(conn, month=month, target_person_id=person_id)
    household_income_month = _compute_income_metrics(conn, month=month, target_person_id=person_id)
    return {
        "month": month,
        "view": view,
        "person_id": person_id,
        "cards": {
            "household_expense_cents": household_month["household_total_cents"],
            "individual_expense_cents": expense_metrics["individual_total_cents"],
            "selected_expense_cents": selected_expense_total,
            "household_income_cents": household_income_month["household_total_cents"],
            "individual_income_cents": income_metrics["individual_total_cents"],
            "selected_income_cents": (
                income_metrics["individual_total_cents"]
                if view == "individual"
                else income_metrics["household_total_cents"]
            ),
            "net_worth_cents": net_worth_metrics["net_worth_cents"],
        },
        "expense_breakdown": [
            {"category": category, "value_cents": value}
            for category, value in sorted(
                selected_expense_breakdown.items(), key=lambda item: item[1], reverse=True
            )
        ],
        "income_breakdown": [
            {"category": category, "value_cents": value}
            for category, value in sorted(
                selected_income_breakdown.items(), key=lambda item: item[1], reverse=True
            )
        ],
        "expense_trend": expense_trend,
        "income_trend": income_trend,
        "cashflow_sankey": cashflow_sankey,
        "net_worth_distribution": net_worth_metrics["distribution"],
        "net_worth_trend": net_worth_trend,
    }


def _normalize_pocket_payload(conn: sqlite3.Connection, payload: dict) -> dict:
    name = str(payload.get("name", "")).strip()
    if not name:
        raise ValidationError("name est obligatoire")
    category = str(payload.get("category", "")).strip()
    if category not in POCKET_CATEGORIES:
        raise ValidationError(f"category invalide. options: {', '.join(POCKET_CATEGORIES)}")
    owner_type = str(payload.get("owner_type", "")).strip()
    if owner_type not in {"household", "person"}:
        raise ValidationError("owner_type doit etre household ou person")

    owner_person_id = payload.get("owner_person_id")
    if owner_type == "person":
        if owner_person_id is None:
            raise ValidationError("owner_person_id est obligatoire quand owner_type = person")
        owner_person_id = _parse_int(owner_person_id, "owner_person_id")
        ensure_person_exists(conn, owner_person_id)
    else:
        owner_person_id = None

    currency = str(payload.get("currency") or DEFAULT_CURRENCY).upper()
    notes = str(payload.get("notes", "")).strip()
    return {
        "name": name,
        "category": category,
        "owner_type": owner_type,
        "owner_person_id": owner_person_id,
        "currency": currency or DEFAULT_CURRENCY,
        "notes": notes,
    }


def list_pockets(conn: sqlite3.Connection, filters: dict) -> list[dict]:
    sql = """
        SELECT p.*, owner.name AS owner_name
        FROM pockets p
        LEFT JOIN persons owner ON owner.id = p.owner_person_id
        WHERE 1 = 1
    """
    params: list[object] = []
    owner_type = _optional_text(filters.get("owner_type"))
    if owner_type:
        sql += " AND p.owner_type = ?"
        params.append(owner_type)
    person_id = _optional_text(filters.get("person_id"))
    if person_id:
        sql += " AND p.owner_person_id = ?"
        params.append(_parse_int(person_id, "person_id"))
    category = _optional_text(filters.get("category"))
    if category:
        sql += " AND p.category = ?"
        params.append(category)
    sql += " ORDER BY p.created_at DESC, p.id DESC"
    rows = conn.execute(sql, tuple(params)).fetchall()
    return rows_to_dicts(rows)


def get_pocket(conn: sqlite3.Connection, pocket_id: int) -> dict:
    row = conn.execute(
        """
        SELECT p.*, owner.name AS owner_name
        FROM pockets p
        LEFT JOIN persons owner ON owner.id = p.owner_person_id
        WHERE p.id = ?
        """,
        (pocket_id,),
    ).fetchone()
    if row is None:
        raise ValidationError("pocket introuvable")
    return row_to_dict(row)


def create_pocket(conn: sqlite3.Connection, payload: dict) -> dict:
    data = _normalize_pocket_payload(conn, payload)
    cursor = conn.execute(
        """
        INSERT INTO pockets (name, category, owner_type, owner_person_id, currency, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["name"],
            data["category"],
            data["owner_type"],
            data["owner_person_id"],
            data["currency"],
            data["notes"],
        ),
    )
    return get_pocket(conn, cursor.lastrowid)


def update_pocket(conn: sqlite3.Connection, pocket_id: int, payload: dict) -> dict:
    existing = conn.execute("SELECT id FROM pockets WHERE id = ?", (pocket_id,)).fetchone()
    if existing is None:
        raise ValidationError("pocket introuvable")
    data = _normalize_pocket_payload(conn, payload)
    conn.execute(
        """
        UPDATE pockets
        SET name = ?, category = ?, owner_type = ?, owner_person_id = ?,
            currency = ?, notes = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["name"],
            data["category"],
            data["owner_type"],
            data["owner_person_id"],
            data["currency"],
            data["notes"],
            pocket_id,
        ),
    )
    return get_pocket(conn, pocket_id)


def delete_pocket(conn: sqlite3.Connection, pocket_id: int) -> None:
    cursor = conn.execute("DELETE FROM pockets WHERE id = ?", (pocket_id,))
    if cursor.rowcount == 0:
        raise ValidationError("pocket introuvable")


def _normalize_wealth_entry_payload(conn: sqlite3.Connection, payload: dict) -> dict:
    pocket_id = _parse_int(payload.get("pocket_id"), "pocket_id")
    pocket = conn.execute("SELECT id FROM pockets WHERE id = ?", (pocket_id,)).fetchone()
    if pocket is None:
        raise ValidationError("pocket_id introuvable")

    entry_date = str(payload.get("entry_date", "")).strip()
    _parse_iso_date(entry_date, "entry_date")
    entry_kind = str(payload.get("entry_kind", "")).strip()
    if entry_kind not in {"snapshot", "transaction"}:
        raise ValidationError("entry_kind doit etre snapshot ou transaction")
    amount_cents = _parse_int(payload.get("amount_cents"), "amount_cents")
    if entry_kind == "snapshot" and amount_cents < 0:
        raise ValidationError("snapshot ne peut pas etre negatif")
    description = str(payload.get("description", "")).strip()
    return {
        "pocket_id": pocket_id,
        "entry_date": entry_date,
        "entry_kind": entry_kind,
        "amount_cents": amount_cents,
        "description": description,
    }


def list_wealth_entries(conn: sqlite3.Connection, filters: dict) -> list[dict]:
    sql = """
        SELECT
            w.*,
            p.name AS pocket_name,
            p.category AS pocket_category,
            p.owner_type AS pocket_owner_type,
            p.owner_person_id AS pocket_owner_person_id
        FROM wealth_entries w
        JOIN pockets p ON p.id = w.pocket_id
        WHERE 1 = 1
    """
    params: list[object] = []
    pocket_id = _optional_text(filters.get("pocket_id"))
    if pocket_id:
        sql += " AND w.pocket_id = ?"
        params.append(_parse_int(pocket_id, "pocket_id"))
    month = _optional_text(filters.get("month"))
    if month:
        month_range = parse_month(month)
        sql += " AND w.entry_date BETWEEN ? AND ?"
        params.extend([month_range.start_date.isoformat(), month_range.end_date.isoformat()])
    sql += " ORDER BY w.entry_date DESC, w.id DESC"
    rows = conn.execute(sql, tuple(params)).fetchall()
    return rows_to_dicts(rows)


def get_wealth_entry(conn: sqlite3.Connection, entry_id: int) -> dict:
    row = conn.execute(
        """
        SELECT
            w.*,
            p.name AS pocket_name,
            p.category AS pocket_category
        FROM wealth_entries w
        JOIN pockets p ON p.id = w.pocket_id
        WHERE w.id = ?
        """,
        (entry_id,),
    ).fetchone()
    if row is None:
        raise ValidationError("entree de patrimoine introuvable")
    return row_to_dict(row)


def create_wealth_entry(conn: sqlite3.Connection, payload: dict) -> dict:
    data = _normalize_wealth_entry_payload(conn, payload)
    cursor = conn.execute(
        """
        INSERT INTO wealth_entries (pocket_id, entry_date, entry_kind, amount_cents, description)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            data["pocket_id"],
            data["entry_date"],
            data["entry_kind"],
            data["amount_cents"],
            data["description"],
        ),
    )
    return get_wealth_entry(conn, cursor.lastrowid)


def update_wealth_entry(conn: sqlite3.Connection, entry_id: int, payload: dict) -> dict:
    existing = conn.execute("SELECT id FROM wealth_entries WHERE id = ?", (entry_id,)).fetchone()
    if existing is None:
        raise ValidationError("entree de patrimoine introuvable")
    data = _normalize_wealth_entry_payload(conn, payload)
    conn.execute(
        """
        UPDATE wealth_entries
        SET pocket_id = ?, entry_date = ?, entry_kind = ?, amount_cents = ?, description = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            data["pocket_id"],
            data["entry_date"],
            data["entry_kind"],
            data["amount_cents"],
            data["description"],
            entry_id,
        ),
    )
    return get_wealth_entry(conn, entry_id)


def delete_wealth_entry(conn: sqlite3.Connection, entry_id: int) -> None:
    cursor = conn.execute("DELETE FROM wealth_entries WHERE id = ?", (entry_id,))
    if cursor.rowcount == 0:
        raise ValidationError("entree de patrimoine introuvable")


def validate_api_month(month: str | None) -> str:
    if not month:
        return datetime.utcnow().strftime("%Y-%m")
    parse_month(month)
    return month
