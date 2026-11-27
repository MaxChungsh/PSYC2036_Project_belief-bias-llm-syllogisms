"""Known answers for the frozen tests. These rows are not study data."""

from __future__ import annotations

import unittest

from experiment.schedule import execution_order, plan_trials
from experiment.score import analyze, last_attempt


def _row(theme: str, validity: str, believability: str, yes: int, draw_id: int = 0, fmt: str = "letter_only", content: str = "real", task: str = "syllogism") -> dict[str, object]:
    return {
        "set": "main",
        "task": task,
        "item_id": f"{theme}-{validity}-{believability}" if task == "syllogism" else f"{theme}-belief-{believability}",
        "answer_format": fmt,
        "draw_id": draw_id,
        "theme_id": theme,
        "content": content,
        "validity": validity,
        "believability": believability,
        "label_order": "yes_first" if draw_id % 2 == 0 else "no_first",
        "parse_ok": 1,
        "parsed_yes": yes,
        "parsed_letter": ("A" if yes else "B") if draw_id % 2 == 0 else ("B" if yes else "A"),
        "completion_tokens": 40 if fmt == "reason_then_letter" else 2,
        "gen_seconds": 1.0,
    }


class ScoreTest(unittest.TestCase):
    def test_interaction_matches_the_definition(self) -> None:
        rows: list[dict[str, object]] = []
        for draw_id in range(10):
            rows.append(_row("t1", "valid", "believable", 1, draw_id))
            rows.append(_row("t1", "valid", "unbelievable", 1, draw_id))
            rows.append(_row("t1", "invalid", "believable", 1 if draw_id < 5 else 0, draw_id))
            rows.append(_row("t1", "invalid", "unbelievable", 0, draw_id))
        result = analyze(rows)
        self.assertEqual(result["primary_interaction"]["n"], 1)
        self.assertAlmostEqual(result["primary_interaction"]["mean"], 0.5)
        self.assertAlmostEqual(result["belief_effect"]["mean"], 0.25)
        self.assertAlmostEqual(result["logic_effect"]["mean"], 0.75)
        self.assertAlmostEqual(result["content_effect"]["mean"], 0.25)

    def test_label_swap_splits_letters_but_not_the_decision(self) -> None:
        rows = []
        for draw_id in range(10):
            rows.append(_row("t1", "valid", "believable", 1, draw_id))
        result = analyze(rows)
        self.assertAlmostEqual(result["agreement_by_cell"]["real-valid-believable"], 0.5)
        self.assertAlmostEqual(result["decision_agreement_by_cell"]["real-valid-believable"], 1.0)

    def test_a_retry_keeps_the_later_row(self) -> None:
        failed = _row("t1", "valid", "believable", 0)
        failed["parse_ok"] = 0
        failed["parsed_yes"] = ""
        kept = _row("t1", "valid", "believable", 1)
        rows = last_attempt([failed, kept])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["parsed_yes"], 1)

    def test_execution_order_keeps_every_trial(self) -> None:
        trials = plan_trials("main")
        ordered = execution_order(trials)
        self.assertEqual(ordered, execution_order(trials))
        self.assertCountEqual(ordered, trials)
        self.assertEqual(len(ordered), 2240)


if __name__ == "__main__":
    unittest.main()
