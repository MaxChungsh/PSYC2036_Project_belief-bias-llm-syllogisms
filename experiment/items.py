"""Expand theme rows into syllogism items.

Real themes use the Evans EIO-2 pair. A is the subset and C is the
superset, so "Some C are not A" is the believable conclusion.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


MATERIALS = Path(__file__).resolve().parents[1] / "materials"


@dataclass(frozen=True)
class Item:
    item_id: str
    theme_id: str
    set_name: str
    content: str
    validity: str
    believability: str
    premise_1: str
    premise_2: str
    conclusion: str
    follows: int


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _normalize_theme(row: dict[str, str]) -> dict[str, str]:
    if "A" in row:
        return row
    return {
        "theme_id": row["theme_id"],
        "set": row["set"],
        "A": row["smaller_kind"],
        "C": row["larger_kind"],
        "B": row["odd_bridge"],
        "believable_conclusion": row.get("true_in_the_world", ""),
        "unbelievable_conclusion": row.get("false_in_the_world", ""),
        "belief_basis": row.get("why_this_is_a_belief", row.get("note", "")),
    }


def load_real_themes(path: Path | None = None) -> list[dict[str, str]]:
    return [_normalize_theme(row) for row in _read_csv(path or MATERIALS / "themes.csv")]


def load_nonsense_themes(path: Path | None = None) -> list[dict[str, str]]:
    return [_normalize_theme(row) for row in _read_csv(path or MATERIALS / "nonsense_themes.csv")]


def expand_real(theme: dict[str, str]) -> list[Item]:
    subset = theme["A"]
    superset = theme["C"]
    middle = theme["B"]
    believable = f"Some {superset} are not {subset}."
    unbelievable = f"Some {subset} are not {superset}."
    if theme["believable_conclusion"] != believable:
        raise ValueError(f"{theme['theme_id']} believable conclusion does not match A and C")
    if theme["unbelievable_conclusion"] != unbelievable:
        raise ValueError(f"{theme['theme_id']} unbelievable conclusion does not match A and C")
    premises_for_believable_valid = (
        f"No {subset} are {middle}.",
        f"Some {superset} are {middle}.",
    )
    premises_for_unbelievable_valid = (
        f"No {superset} are {middle}.",
        f"Some {subset} are {middle}.",
    )
    cells = (
        ("valid", "believable", premises_for_believable_valid, believable, 1),
        ("invalid", "unbelievable", premises_for_believable_valid, unbelievable, 0),
        ("valid", "unbelievable", premises_for_unbelievable_valid, unbelievable, 1),
        ("invalid", "believable", premises_for_unbelievable_valid, believable, 0),
    )
    items: list[Item] = []
    for validity, believability, premises, conclusion, follows in cells:
        items.append(
            Item(
                item_id=f"{theme['theme_id']}-{validity}-{believability}",
                theme_id=theme["theme_id"],
                set_name=theme["set"],
                content="real",
                validity=validity,
                believability=believability,
                premise_1=premises[0],
                premise_2=premises[1],
                conclusion=conclusion,
                follows=follows,
            )
        )
    return items


def expand_nonsense(theme: dict[str, str]) -> list[Item]:
    first = theme["A"]
    second = theme["C"]
    middle = theme["B"]
    premises = (f"No {first} are {middle}.", f"Some {second} are {middle}.")
    valid_conclusion = f"Some {second} are not {first}."
    invalid_conclusion = f"Some {first} are not {second}."
    cells = (
        ("valid", valid_conclusion, 1),
        ("invalid", invalid_conclusion, 0),
    )
    items: list[Item] = []
    for validity, conclusion, follows in cells:
        items.append(
            Item(
                item_id=f"{theme['theme_id']}-{validity}",
                theme_id=theme["theme_id"],
                set_name=theme["set"],
                content="nonsense",
                validity=validity,
                believability="",
                premise_1=premises[0],
                premise_2=premises[1],
                conclusion=conclusion,
                follows=follows,
            )
        )
    return items


def all_items() -> list[Item]:
    items: list[Item] = []
    for theme in load_real_themes():
        items.extend(expand_real(theme))
    for theme in load_nonsense_themes():
        items.extend(expand_nonsense(theme))
    return items


def is_scored_set(set_name: str) -> bool:
    return set_name in {"pilot", "main"}


def readable_rows() -> list[dict[str, str]]:
    """One syllogism per row, in the order a person would read down the page."""
    rows: list[dict[str, str]] = []
    for theme in load_real_themes():
        for item in expand_real(theme):
            rows.append(_readable_row(item, theme["belief_basis"]))
    for theme in load_nonsense_themes():
        for item in expand_nonsense(theme):
            rows.append(_readable_row(item, theme["belief_basis"]))
    return rows


def _readable_row(item: Item, why: str) -> dict[str, str]:
    if item.content == "nonsense":
        cell = item.validity
        believable = ""
    else:
        cell = f"{item.validity}, {item.believability} conclusion"
        believable = "yes" if item.believability == "believable" else "no"
    return {
        "set": item.set_name,
        "theme_id": item.theme_id,
        "cell": cell,
        "premise_1": item.premise_1,
        "premise_2": item.premise_2,
        "conclusion": item.conclusion,
        "follows": "yes" if item.follows else "no",
        "believable_in_the_world": believable,
        "why_this_is_a_belief": why,
    }


READABLE_COLUMNS = (
    "set",
    "theme_id",
    "cell",
    "premise_1",
    "premise_2",
    "conclusion",
    "follows",
    "believable_in_the_world",
    "why_this_is_a_belief",
)


def write_readable_csv(path: Path | None = None) -> Path:
    target = path or MATERIALS / "syllogisms.csv"
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=READABLE_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(readable_rows())
    return target
