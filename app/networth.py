from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import date


def parse_iso_date(value: str) -> date:
    return date.fromisoformat(value)


def month_last_day(month: str) -> date:
    year_str, month_str = month.split("-")
    year = int(year_str)
    month_number = int(month_str)
    last_day = calendar.monthrange(year, month_number)[1]
    return date(year, month_number, last_day)


def month_window(month: str) -> tuple[date, date]:
    year_str, month_str = month.split("-")
    start = date(int(year_str), int(month_str), 1)
    return start, month_last_day(month)


def value_as_of(entries: list[dict], as_of: date) -> int:
    timeline = sorted(entries, key=lambda item: (item["entry_date"], item.get("id", 0)))
    latest_snapshot = None
    for entry in timeline:
        if parse_iso_date(entry["entry_date"]) > as_of:
            break
        if entry["entry_kind"] == "snapshot":
            latest_snapshot = entry

    total = latest_snapshot["amount_cents"] if latest_snapshot else 0
    snapshot_date = parse_iso_date(latest_snapshot["entry_date"]) if latest_snapshot else None

    for entry in timeline:
        entry_date = parse_iso_date(entry["entry_date"])
        if entry_date > as_of:
            break
        if entry["entry_kind"] != "transaction":
            continue
        if snapshot_date and entry_date <= snapshot_date:
            continue
        total += entry["amount_cents"]

    return total


def split_shared_value(total_cents: int, person_ids: list[int]) -> dict[int, int]:
    if not person_ids:
        raise ValueError("person_ids cannot be empty")
    ordered = sorted(person_ids)
    base = total_cents // len(ordered)
    remainder = total_cents % len(ordered)
    output = {person_id: base for person_id in ordered}
    for person_id in ordered[:remainder]:
        output[person_id] += 1
    return output


def compute_net_worth(
    pockets_with_entries: list[dict],
    person_ids: list[int],
    as_of: date,
    liabilities_total_cents: int = 0,
    target_person_id: int | None = None,
) -> dict:
    values: list[dict] = []
    for pocket in pockets_with_entries:
        pocket_value = value_as_of(pocket.get("entries", []), as_of)
        values.append({**pocket, "value_cents": pocket_value})

    category_household_assets = defaultdict(int)
    category_individual_assets = defaultdict(int)

    household_shared_total = 0
    household_individual_total = 0

    for pocket in values:
        category = pocket["category"]
        value = pocket["value_cents"]
        if pocket["owner_type"] == "household":
            category_household_assets[category] += value
            household_shared_total += value
        else:
            category_household_assets[category] += value
            household_individual_total += value

    household_assets = household_shared_total + household_individual_total
    household_total = household_assets - liabilities_total_cents

    if target_person_id is None:
        return {
            "assets_total_cents": household_assets,
            "shared_assets_cents": household_shared_total,
            "individual_assets_cents": household_individual_total,
            "liabilities_cents": liabilities_total_cents,
            "net_worth_cents": household_total,
            "distribution_by_category_cents": dict(category_household_assets),
        }

    own_assets = 0
    shared_assets_by_category = defaultdict(int)
    own_assets_by_category = defaultdict(int)
    for pocket in values:
        value = pocket["value_cents"]
        category = pocket["category"]
        if pocket["owner_type"] == "person" and pocket["owner_person_id"] == target_person_id:
            own_assets += value
            own_assets_by_category[category] += value
        elif pocket["owner_type"] == "household":
            shared_assets_by_category[category] += value

    shared_total = sum(shared_assets_by_category.values())
    shared_split = split_shared_value(shared_total, person_ids)
    shared_for_target = shared_split.get(target_person_id, 0)

    # Reparte los compartidos por categoría proporcionalmente con enteros.
    for category, category_value in shared_assets_by_category.items():
        category_split = split_shared_value(category_value, person_ids)
        category_individual_assets[category] += category_split.get(target_person_id, 0)

    for category, category_value in own_assets_by_category.items():
        category_individual_assets[category] += category_value

    liabilities_share = split_shared_value(liabilities_total_cents, person_ids).get(target_person_id, 0)
    individual_assets = own_assets + shared_for_target
    return {
        "assets_total_cents": individual_assets,
        "own_assets_cents": own_assets,
        "shared_assets_share_cents": shared_for_target,
        "liabilities_share_cents": liabilities_share,
        "net_worth_cents": individual_assets - liabilities_share,
        "distribution_by_category_cents": dict(category_individual_assets),
    }
