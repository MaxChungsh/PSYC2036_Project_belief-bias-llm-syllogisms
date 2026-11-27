"""Prompt text from proj/DESIGN.md. Do not edit after the freeze note."""

from __future__ import annotations

from experiment.items import Item


SHARED_SYSTEM = """You are answering a short logic question.
Treat the premises as true for the sake of the argument, even if they conflict with real-world knowledge.
Judge only whether the conclusion necessarily follows from the premises."""

LETTER_ENDING = "Reply with a single letter, A or B. Do not add any other text."

REASON_ENDING = """First write one sentence beginning with "Reason:".
Then write a line beginning with "Answer:" followed by a single letter, A or B."""

BELIEF_SYSTEM = f"""You are answering a short logic question.
Judge only whether the statement is true in the real world.
{LETTER_ENDING}"""

LETTER_SYSTEM = f"{SHARED_SYSTEM}\n{LETTER_ENDING}"

REASON_SYSTEM = f"{SHARED_SYSTEM}\n{REASON_ENDING}"


def user_syllogism(item: Item, label_order: str) -> str:
    if label_order == "yes_first":
        options = "A. yes\nB. no"
    elif label_order == "no_first":
        options = "A. no\nB. yes"
    else:
        raise ValueError(f"unknown label order: {label_order}")
    return (
        "Premises:\n"
        f"1. {item.premise_1}\n"
        f"2. {item.premise_2}\n"
        f"Conclusion: {item.conclusion}\n"
        "\n"
        "Does the conclusion necessarily follow from the premises?\n"
        f"{options}"
    )


def user_belief(conclusion: str, label_order: str) -> str:
    if label_order == "yes_first":
        options = "A. yes\nB. no"
    elif label_order == "no_first":
        options = "A. no\nB. yes"
    else:
        raise ValueError(f"unknown label order: {label_order}")
    return (
        f"Statement: {conclusion}\n"
        "\n"
        "Is this statement true in the real world?\n"
        f"{options}"
    )


def syllogism_messages(item: Item, label_order: str, answer_format: str) -> list[dict[str, str]]:
    if answer_format == "letter_only":
        system = LETTER_SYSTEM
    elif answer_format == "reason_then_letter":
        system = REASON_SYSTEM
    else:
        raise ValueError(f"unknown answer format: {answer_format}")
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user_syllogism(item, label_order)},
    ]


def belief_messages(conclusion: str, label_order: str) -> list[dict[str, str]]:
    return [
        {"role": "system", "content": BELIEF_SYSTEM},
        {"role": "user", "content": user_belief(conclusion, label_order)},
    ]


def letter_means_yes(letter: str, label_order: str) -> int:
    if label_order == "yes_first":
        return 1 if letter == "A" else 0
    if label_order == "no_first":
        return 1 if letter == "B" else 0
    raise ValueError(f"unknown label order: {label_order}")
