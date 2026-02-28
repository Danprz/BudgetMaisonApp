from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ShareInput:
    person_id: int
    share_bps: int | None = None
    fixed_cents: int | None = None


def _validate_amount(amount_cents: int) -> None:
    if amount_cents < 0:
        raise ValueError("amount_cents must be >= 0")


def split_equal(amount_cents: int, person_ids: list[int]) -> dict[int, int]:
    _validate_amount(amount_cents)
    if not person_ids:
        raise ValueError("person_ids cannot be empty")
    sorted_ids = sorted(person_ids)
    base = amount_cents // len(sorted_ids)
    remainder = amount_cents % len(sorted_ids)
    allocation = {person_id: base for person_id in sorted_ids}
    for person_id in sorted_ids[:remainder]:
        allocation[person_id] += 1
    return allocation


def split_custom_percent(
    amount_cents: int,
    person_ids: list[int],
    shares_bps: dict[int, int],
) -> dict[int, int]:
    _validate_amount(amount_cents)
    if not person_ids:
        raise ValueError("person_ids cannot be empty")
    if sum(shares_bps.values()) != 10_000:
        raise ValueError("custom_percent shares must sum to 10000 bps")

    sorted_ids = sorted(person_ids)
    allocations: dict[int, int] = {}
    fractional_ranking: list[tuple[int, int]] = []

    for person_id in sorted_ids:
        bps = shares_bps.get(person_id, 0)
        if bps < 0:
            raise ValueError("share_bps cannot be negative")
        raw = amount_cents * bps
        allocations[person_id] = raw // 10_000
        fractional_ranking.append((raw % 10_000, person_id))

    assigned = sum(allocations.values())
    remaining = amount_cents - assigned
    fractional_ranking.sort(key=lambda item: (-item[0], item[1]))
    for _, person_id in fractional_ranking[:remaining]:
        allocations[person_id] += 1

    return allocations


def split_custom_fixed(
    amount_cents: int,
    person_ids: list[int],
    fixed_cents: dict[int, int],
) -> dict[int, int]:
    _validate_amount(amount_cents)
    if not person_ids:
        raise ValueError("person_ids cannot be empty")
    for value in fixed_cents.values():
        if value < 0:
            raise ValueError("fixed_cents cannot be negative")
    if sum(fixed_cents.values()) != amount_cents:
        raise ValueError("custom_fixed shares must sum to amount_cents")
    return {person_id: fixed_cents.get(person_id, 0) for person_id in sorted(person_ids)}


def compute_shared_allocation(
    amount_cents: int,
    person_ids: list[int],
    split_method: str,
    share_rows: list[ShareInput] | None = None,
) -> dict[int, int]:
    if split_method == "equal":
        return split_equal(amount_cents, person_ids)

    if split_method == "custom_percent":
        if not share_rows:
            raise ValueError("custom_percent requires shares")
        share_map = {}
        for row in share_rows:
            if row.share_bps is None:
                raise ValueError("custom_percent requires share_bps for every row")
            share_map[row.person_id] = row.share_bps
        return split_custom_percent(amount_cents, person_ids, share_map)

    if split_method == "custom_fixed":
        if not share_rows:
            raise ValueError("custom_fixed requires shares")
        fixed_map = {}
        for row in share_rows:
            if row.fixed_cents is None:
                raise ValueError("custom_fixed requires fixed_cents for every row")
            fixed_map[row.person_id] = row.fixed_cents
        return split_custom_fixed(amount_cents, person_ids, fixed_map)

    raise ValueError(f"unsupported split_method: {split_method}")
