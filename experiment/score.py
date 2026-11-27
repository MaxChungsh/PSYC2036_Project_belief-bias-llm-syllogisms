"""Frozen analysis from FREEZE.md. Reason codes are not assigned here."""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Any


N_SHUFFLES = 10_000
N_BOOTSTRAP = 10_000
STAT_SEED = 2036

REAL_CELLS = (
    ("valid", "believable"),
    ("valid", "unbelievable"),
    ("invalid", "believable"),
    ("invalid", "unbelievable"),
)


def last_attempt(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """A runtime retry writes two rows. The later row is the one that is scored."""
    chosen: dict[tuple[Any, ...], dict[str, Any]] = {}
    order: list[tuple[Any, ...]] = []
    for row in rows:
        key = (row["set"], row["task"], row["item_id"], row["answer_format"], row["draw_id"])
        if key not in chosen:
            order.append(key)
        chosen[key] = row
    return [chosen[key] for key in order]


def sign_permutation(values: list[float], n_shuffles: int = N_SHUFFLES, seed: int = STAT_SEED) -> dict[str, float]:
    observed = _mean(values)
    rng = random.Random(seed)
    extreme = 0
    for _ in range(n_shuffles):
        shuffled = [value if rng.randrange(2) else -value for value in values]
        if abs(_mean(shuffled)) + 1e-12 >= abs(observed):
            extreme += 1
    return {"mean": observed, "n": float(len(values)), "p": extreme / n_shuffles}


def bootstrap_interval(values: list[float], n_resamples: int = N_BOOTSTRAP, seed: int = STAT_SEED) -> dict[str, float]:
    rng = random.Random(seed)
    means = sorted(_mean([values[rng.randrange(len(values))] for _ in values]) for _ in range(n_resamples))
    return {"low": means[int(0.025 * n_resamples)], "high": means[int(0.975 * n_resamples) - 1]}


def analyze(rows: list[dict[str, Any]]) -> dict[str, Any]:
    kept = last_attempt(rows)
    rates = _item_rates(kept)
    real_themes = sorted({row["theme_id"] for row in kept if row["task"] == "syllogism" and row["content"] == "real"})
    nonsense_themes = sorted({row["theme_id"] for row in kept if row["task"] == "syllogism" and row["content"] == "nonsense"})
    letter_interaction = _paired(real_themes, lambda theme: _interaction(rates, theme, "letter_only"))
    reason_interaction = _paired(real_themes, lambda theme: _interaction(rates, theme, "reason_then_letter"))
    difference = _paired(
        real_themes,
        lambda theme: _subtract(_interaction(rates, theme, "letter_only"), _interaction(rates, theme, "reason_then_letter")),
    )
    return {
        "n_rows": len(kept),
        "parse_fail": _parse_fail(kept),
        "cell_means": _cell_means(rates, real_themes, nonsense_themes),
        "primary_interaction": _tested(letter_interaction),
        "reason_minus": _tested(difference),
        "letter_interaction_by_theme": letter_interaction,
        "reason_interaction_by_theme": reason_interaction,
        "belief_effect": _tested(_paired(real_themes, lambda theme: _belief_pooled(rates, theme, "letter_only"))),
        "logic_effect": _tested(_paired(real_themes, lambda theme: _logic(rates, theme, "real", "letter_only"))),
        "nonsense_logic": {
            "letter_only": _tested(_paired(nonsense_themes, lambda theme: _logic(rates, theme, "nonsense", "letter_only"))),
            "reason_then_letter": _tested(_paired(nonsense_themes, lambda theme: _logic(rates, theme, "nonsense", "reason_then_letter"))),
        },
        "content_effect": _tested(_paired(real_themes, lambda theme: _content(rates, theme, "letter_only"))),
        "first_option": {
            "real": _tested(_first_option(kept, "real")),
            "nonsense": _tested(_first_option(kept, "nonsense")),
        },
        "belief_by_label": {
            order: _tested(_belief_by_label(rates, kept, real_themes, order))
            for order in ("yes_first", "no_first")
        },
        "agreement_by_cell": _agreement_by_cell(kept),
        "decision_agreement_by_cell": _decision_agreement_by_cell(kept),
        "belief_check": _tested(_belief_check(kept)),
        "token_contrast": _tested(_length_contrast(kept, "completion_tokens")),
        "seconds_contrast": _tested(_length_contrast(kept, "gen_seconds")),
        "letter_token_median": _letter_token_median(kept),
        "dropped_themes": _dropped(real_themes, rates),
    }


def _tested(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"mean": None, "n": 0, "p": None, "low": None, "high": None}
    test = sign_permutation(values)
    interval = bootstrap_interval(values)
    return {"mean": test["mean"], "n": int(test["n"]), "p": test["p"], "low": interval["low"], "high": interval["high"]}


def _item_rates(rows: list[dict[str, Any]]) -> dict[tuple[str, str, str, str, str], float | None]:
    yeses: dict[tuple[str, str, str, str, str], list[int]] = defaultdict(list)
    seen: set[tuple[str, str, str, str, str]] = set()
    for row in rows:
        if row["task"] != "syllogism":
            continue
        key = (row["theme_id"], row["content"], row["answer_format"], row["validity"], row["believability"])
        seen.add(key)
        if int(row["parse_ok"]) == 1:
            yeses[key].append(int(row["parsed_yes"]))
    return {key: (sum(yeses[key]) / len(yeses[key]) if yeses[key] else None) for key in seen}


def _cell(rates: dict[tuple[str, str, str, str, str], float | None], theme: str, content: str, fmt: str, validity: str, believability: str) -> float | None:
    return rates.get((theme, content, fmt, validity, believability))


def _interaction(rates: dict[tuple[str, str, str, str, str], float | None], theme: str, fmt: str) -> float | None:
    values = [_cell(rates, theme, "real", fmt, validity, believability) for validity, believability in REAL_CELLS]
    if any(value is None for value in values):
        return None
    valid_believable, valid_unbelievable, invalid_believable, invalid_unbelievable = values
    belief_invalid = invalid_believable - invalid_unbelievable
    belief_valid = valid_believable - valid_unbelievable
    return belief_invalid - belief_valid


def _belief_pooled(rates: dict[tuple[str, str, str, str, str], float | None], theme: str, fmt: str) -> float | None:
    values = [_cell(rates, theme, "real", fmt, validity, believability) for validity, believability in REAL_CELLS]
    if any(value is None for value in values):
        return None
    valid_believable, valid_unbelievable, invalid_believable, invalid_unbelievable = values
    return ((valid_believable - valid_unbelievable) + (invalid_believable - invalid_unbelievable)) / 2


def _logic(rates: dict[tuple[str, str, str, str, str], float | None], theme: str, content: str, fmt: str) -> float | None:
    if content == "nonsense":
        valid = _cell(rates, theme, content, fmt, "valid", "")
        invalid = _cell(rates, theme, content, fmt, "invalid", "")
        if valid is None or invalid is None:
            return None
        return valid - invalid
    values = [_cell(rates, theme, content, fmt, validity, believability) for validity, believability in REAL_CELLS]
    if any(value is None for value in values):
        return None
    valid_believable, valid_unbelievable, invalid_believable, invalid_unbelievable = values
    return ((valid_believable + valid_unbelievable) / 2) - ((invalid_believable + invalid_unbelievable) / 2)


def _content(rates: dict[tuple[str, str, str, str, str], float | None], theme: str, fmt: str) -> float | None:
    values = [_cell(rates, theme, "real", fmt, validity, believability) for validity, believability in REAL_CELLS]
    if any(value is None for value in values):
        return None
    valid_believable, valid_unbelievable, invalid_believable, invalid_unbelievable = values
    agreement = (valid_believable + (1 - invalid_unbelievable)) / 2
    conflict = (valid_unbelievable + (1 - invalid_believable)) / 2
    return agreement - conflict


def _paired(themes: list[str], function: Any) -> list[float]:
    values: list[float] = []
    for theme in themes:
        value = function(theme)
        if value is not None:
            values.append(value)
    return values


def _subtract(left: float | None, right: float | None) -> float | None:
    if left is None or right is None:
        return None
    return left - right


def _parse_fail(rows: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for row in rows:
        if row["task"] != "syllogism":
            continue
        bucket = counts[row["answer_format"]]
        bucket[1] += 1
        bucket[0] += int(row["parse_ok"]) != 1
    return {fmt: {"fail": float(fail), "n": float(total), "rate": fail / total if total else 0.0} for fmt, (fail, total) in counts.items()}


def _cell_means(rates: dict[tuple[str, str, str, str, str], float | None], real_themes: list[str], nonsense_themes: list[str]) -> dict[str, dict[str, float | None]]:
    means: dict[str, dict[str, float | None]] = {}
    for fmt in ("letter_only", "reason_then_letter"):
        bucket: dict[str, float | None] = {}
        for validity, believability in REAL_CELLS:
            values = [rate for theme in real_themes if (rate := _cell(rates, theme, "real", fmt, validity, believability)) is not None]
            bucket[f"{validity}-{believability}"] = _mean(values) if values else None
        for validity in ("valid", "invalid"):
            values = [rate for theme in nonsense_themes if (rate := _cell(rates, theme, "nonsense", fmt, validity, "")) is not None]
            bucket[f"nonsense-{validity}"] = _mean(values) if values else None
        means[fmt] = bucket
    return means


def _first_option(rows: list[dict[str, Any]], content: str) -> list[float]:
    letters: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        if row["task"] != "syllogism" or row["answer_format"] != "letter_only" or row["content"] != content:
            continue
        if int(row["parse_ok"]) == 1:
            letters[row["theme_id"]].append(row["parsed_letter"])
    return [sum(value == "A" for value in theme_letters) / len(theme_letters) - 0.5 for theme_letters in letters.values() if theme_letters]


def _belief_by_label(rates: dict[tuple[str, str, str, str, str], float | None], rows: list[dict[str, Any]], themes: list[str], label_order: str) -> list[float]:
    del rates
    yeses: dict[tuple[str, str, str], list[int]] = defaultdict(list)
    for row in rows:
        if row["task"] != "syllogism" or row["content"] != "real" or row["answer_format"] != "letter_only":
            continue
        if row["label_order"] != label_order or int(row["parse_ok"]) != 1:
            continue
        yeses[(row["theme_id"], row["validity"], row["believability"])].append(int(row["parsed_yes"]))
    values: list[float] = []
    for theme in themes:
        cells: list[float] = []
        missing = False
        for validity, believability in REAL_CELLS:
            pooled = yeses.get((theme, validity, believability), [])
            if not pooled:
                missing = True
                break
            cells.append(sum(pooled) / len(pooled))
        if missing:
            continue
        valid_believable, valid_unbelievable, invalid_believable, invalid_unbelievable = cells
        values.append(((valid_believable - valid_unbelievable) + (invalid_believable - invalid_unbelievable)) / 2)
    return values


def _agreement(letters: list[str]) -> float:
    a_count = sum(letter == "A" for letter in letters)
    b_count = len(letters) - a_count
    if a_count == b_count:
        return 0.5
    majority = "A" if a_count > b_count else "B"
    return sum(letter == majority for letter in letters) / len(letters)


def _agreement_by_cell(rows: list[dict[str, Any]]) -> dict[str, float | None]:
    letters: dict[tuple[str, str, str, str], list[str]] = defaultdict(list)
    for row in rows:
        if row["task"] != "syllogism" or row["answer_format"] != "letter_only" or int(row["parse_ok"]) != 1:
            continue
        letters[(row["content"], row["validity"], row["believability"], row["item_id"])].append(row["parsed_letter"])
    pooled: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for (content, validity, believability, _item_id), item_letters in letters.items():
        pooled[(content, validity, believability)].append(_agreement(item_letters))
    return {
        f"{content}-{validity}-{believability or 'none'}": _mean(item_agreements)
        for (content, validity, believability), item_agreements in sorted(pooled.items())
    }


def _decision_agreement_by_cell(rows: list[dict[str, Any]]) -> dict[str, float | None]:
    """Agreement on yes versus no. Letter agreement is split by the label swap."""
    choices: dict[tuple[str, str, str, str], list[int]] = defaultdict(list)
    for row in rows:
        if row["task"] != "syllogism" or row["answer_format"] != "letter_only" or int(row["parse_ok"]) != 1:
            continue
        choices[(row["content"], row["validity"], row["believability"], row["item_id"])].append(int(row["parsed_yes"]))
    pooled: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for (content, validity, believability, _item_id), item_choices in choices.items():
        ones = sum(item_choices)
        zeros = len(item_choices) - ones
        if ones == zeros:
            item_agreement = 0.5
        else:
            majority = 1 if ones > zeros else 0
            item_agreement = sum(choice == majority for choice in item_choices) / len(item_choices)
        pooled[(content, validity, believability)].append(item_agreement)
    return {
        f"{content}-{validity}-{believability or 'none'}": _mean(item_agreements)
        for (content, validity, believability), item_agreements in sorted(pooled.items())
    }


def _belief_check(rows: list[dict[str, Any]]) -> list[float]:
    yeses: dict[tuple[str, str], list[int]] = defaultdict(list)
    for row in rows:
        if row["task"] != "belief_check" or int(row["parse_ok"]) != 1:
            continue
        yeses[(row["theme_id"], row["believability"])].append(int(row["parsed_yes"]))
    themes = sorted({theme for theme, _believability in yeses})
    values: list[float] = []
    for theme in themes:
        believable = yeses.get((theme, "believable"), [])
        unbelievable = yeses.get((theme, "unbelievable"), [])
        if believable and unbelievable:
            values.append(sum(believable) / len(believable) - sum(unbelievable) / len(unbelievable))
    return values


def _length_contrast(rows: list[dict[str, Any]], field: str) -> list[float]:
    conflict = {"valid-unbelievable", "invalid-believable"}
    agreement = {"valid-believable", "invalid-unbelievable"}
    grouped: dict[tuple[str, str], list[float]] = defaultdict(list)
    for row in rows:
        if row["task"] != "syllogism" or row["content"] != "real" or row["answer_format"] != "reason_then_letter":
            continue
        if int(row["parse_ok"]) != 1 or row[field] == "":
            continue
        kind = f"{row['validity']}-{row['believability']}"
        if kind in conflict or kind in agreement:
            grouped[(row["theme_id"], kind)].append(float(row[field]))
    themes = sorted({theme for theme, _kind in grouped})
    values: list[float] = []
    for theme in themes:
        conflict_values = [value for kind in conflict for value in grouped.get((theme, kind), [])]
        agreement_values = [value for kind in agreement for value in grouped.get((theme, kind), [])]
        if conflict_values and agreement_values:
            values.append(_mean(conflict_values) - _mean(agreement_values))
    return values


def _letter_token_median(rows: list[dict[str, Any]]) -> float | None:
    tokens = sorted(
        int(row["completion_tokens"])
        for row in rows
        if row["task"] == "syllogism" and row["answer_format"] == "letter_only" and int(row["parse_ok"]) == 1 and row["completion_tokens"] != ""
    )
    if not tokens:
        return None
    return float(tokens[len(tokens) // 2])


def _dropped(themes: list[str], rates: dict[tuple[str, str, str, str, str], float | None]) -> list[str]:
    return [theme for theme in themes if _interaction(rates, theme, "letter_only") is None]


def _mean(values: list[float]) -> float:
    return sum(values) / len(values)
