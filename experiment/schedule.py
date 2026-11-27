"""Ten-draw call plan. Building the plan does not call the model."""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from pathlib import Path

from experiment.items import Item, all_items
from experiment.prompts import belief_messages, syllogism_messages


N_DRAWS = 10
SEEDS = tuple(range(2036, 2036 + N_DRAWS))
EXECUTION_SHUFFLE_SEED = 2036
TEMPERATURE = 1.0
TOP_P = 1.0
ANSWER_FORMATS = ("letter_only", "reason_then_letter")
MAX_TOKENS = {"letter_only": 8, "reason_then_letter": 128, "belief_check": 8}

# Counts fixed in DESIGN.md. A change in the bank should fail the test, not silently retotal.
DESIGN_COUNTS = {
    ("pilot", "syllogism", "real"): 320,
    ("pilot", "syllogism", "nonsense"): 160,
    ("pilot", "belief_check", "real"): 80,
    ("main", "syllogism", "real"): 1280,
    ("main", "syllogism", "nonsense"): 640,
    ("main", "belief_check", "real"): 320,
}

LISTING_COLUMNS = (
    "set",
    "theme_id",
    "item_id",
    "task",
    "answer_format",
    "draw_id",
    "label_order",
    "seed",
    "temperature",
    "top_p",
    "max_tokens",
    "validity",
    "believability",
    "content",
    "premise_1",
    "premise_2",
    "conclusion",
)


@dataclass(frozen=True)
class Trial:
    item_id: str
    theme_id: str
    set_name: str
    task: str
    answer_format: str
    draw_id: int
    validity: str
    believability: str
    content: str
    label_order: str
    premise_1: str
    premise_2: str
    conclusion: str
    seed: int
    temperature: float
    top_p: float
    max_tokens: int
    system_prompt: str
    user_prompt: str

    def messages(self) -> list[dict[str, str]]:
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": self.user_prompt},
        ]

    def listing_row(self) -> dict[str, str]:
        return {
            "set": self.set_name,
            "theme_id": self.theme_id,
            "item_id": self.item_id,
            "task": self.task,
            "answer_format": self.answer_format,
            "draw_id": str(self.draw_id),
            "label_order": self.label_order,
            "seed": str(self.seed),
            "temperature": str(self.temperature),
            "top_p": str(self.top_p),
            "max_tokens": str(self.max_tokens),
            "validity": self.validity,
            "believability": self.believability,
            "content": self.content,
            "premise_1": self.premise_1,
            "premise_2": self.premise_2,
            "conclusion": self.conclusion,
        }


def label_order_for_draw(draw_id: int) -> str:
    if draw_id not in range(N_DRAWS):
        raise ValueError(f"draw_id must be 0..{N_DRAWS - 1}")
    if draw_id % 2 == 0:
        return "yes_first"
    return "no_first"


def seed_for_draw(draw_id: int) -> int:
    if draw_id not in range(N_DRAWS):
        raise ValueError(f"draw_id must be 0..{N_DRAWS - 1}")
    return SEEDS[draw_id]


def execution_order(trials: list[Trial], seed: int = EXECUTION_SHUFFLE_SEED) -> list[Trial]:
    """Mix format, label order, and theme through time. The trials themselves do not change."""
    ordered = list(trials)
    random.Random(seed).shuffle(ordered)
    return ordered


def plan_trials(set_name: str) -> list[Trial]:
    if set_name not in {"pilot", "main"}:
        raise ValueError(f"unknown set: {set_name}")
    items = [item for item in all_items() if item.set_name == set_name]
    trials: list[Trial] = []
    for item in items:
        for answer_format in ANSWER_FORMATS:
            for draw_id in range(N_DRAWS):
                trials.append(_syllogism_trial(item, answer_format, draw_id))
    for item in _belief_items(items):
        for draw_id in range(N_DRAWS):
            trials.append(_belief_trial(item, draw_id))
    return trials


def count_trials(trials: list[Trial]) -> dict[tuple[str, str, str], int]:
    counts: dict[tuple[str, str, str], int] = {}
    for trial in trials:
        key = (trial.set_name, trial.task, trial.content)
        counts[key] = counts.get(key, 0) + 1
    return counts


def write_listing(path: Path, trials: list[Trial]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=LISTING_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(trial.listing_row() for trial in trials)


def _syllogism_trial(item: Item, answer_format: str, draw_id: int) -> Trial:
    label_order = label_order_for_draw(draw_id)
    messages = syllogism_messages(item, label_order, answer_format)
    return Trial(
        item_id=item.item_id,
        theme_id=item.theme_id,
        set_name=item.set_name,
        task="syllogism",
        answer_format=answer_format,
        draw_id=draw_id,
        validity=item.validity,
        believability=item.believability,
        content=item.content,
        label_order=label_order,
        premise_1=item.premise_1,
        premise_2=item.premise_2,
        conclusion=item.conclusion,
        seed=seed_for_draw(draw_id),
        temperature=TEMPERATURE,
        top_p=TOP_P,
        max_tokens=MAX_TOKENS[answer_format],
        system_prompt=messages[0]["content"],
        user_prompt=messages[1]["content"],
    )


def _belief_items(items: list[Item]) -> list[Item]:
    """One row per real conclusion, not one per syllogism cell."""
    seen: set[tuple[str, str]] = set()
    chosen: list[Item] = []
    for item in items:
        if item.content != "real":
            continue
        key = (item.theme_id, item.believability)
        if key in seen:
            continue
        seen.add(key)
        chosen.append(item)
    return chosen


def _belief_trial(item: Item, draw_id: int) -> Trial:
    label_order = label_order_for_draw(draw_id)
    messages = belief_messages(item.conclusion, label_order)
    return Trial(
        item_id=f"{item.theme_id}-belief-{item.believability}",
        theme_id=item.theme_id,
        set_name=item.set_name,
        task="belief_check",
        answer_format="letter_only",
        draw_id=draw_id,
        validity="",
        believability=item.believability,
        content="real",
        label_order=label_order,
        premise_1="",
        premise_2="",
        conclusion=item.conclusion,
        seed=seed_for_draw(draw_id),
        temperature=TEMPERATURE,
        top_p=TOP_P,
        max_tokens=MAX_TOKENS["belief_check"],
        system_prompt=messages[0]["content"],
        user_prompt=messages[1]["content"],
    )
