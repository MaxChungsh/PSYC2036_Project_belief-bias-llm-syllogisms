"""Call plan and log rows. No model, no network."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

from experiment.runner import LOG_COLUMNS, ModelCallError, ModelIdentity, execute_trial
from experiment.schedule import (
    DESIGN_COUNTS,
    N_DRAWS,
    SEEDS,
    TEMPERATURE,
    TOP_P,
    Trial,
    count_trials,
    label_order_for_draw,
    plan_trials,
    write_listing,
)


IDENTITY = ModelIdentity("test-model", "rev", "Q4")


class ScheduleTest(unittest.TestCase):
    def test_draw_seeds_and_label_order(self) -> None:
        self.assertEqual(SEEDS, tuple(range(2036, 2046)))
        self.assertEqual([label_order_for_draw(draw) for draw in range(N_DRAWS)], [
            "yes_first",
            "no_first",
            "yes_first",
            "no_first",
            "yes_first",
            "no_first",
            "yes_first",
            "no_first",
            "yes_first",
            "no_first",
        ])

    def test_design_counts(self) -> None:
        for set_name in ("pilot", "main"):
            counts = count_trials(plan_trials(set_name))
            for key, expected in DESIGN_COUNTS.items():
                if key[0] == set_name:
                    self.assertEqual(counts[key], expected)
            self.assertEqual(sum(counts.values()), sum(value for key, value in DESIGN_COUNTS.items() if key[0] == set_name))

    def test_each_item_reuses_the_same_ten_seeds(self) -> None:
        trials = plan_trials("pilot")
        grouped: dict[tuple[str, str, str], list[Trial]] = {}
        for trial in trials:
            grouped.setdefault((trial.task, trial.item_id, trial.answer_format), []).append(trial)
        for draws in grouped.values():
            self.assertEqual([trial.draw_id for trial in draws], list(range(N_DRAWS)))
            self.assertEqual([trial.seed for trial in draws], list(SEEDS))
            self.assertEqual(sum(trial.label_order == "yes_first" for trial in draws), 5)
            self.assertEqual(sum(trial.label_order == "no_first" for trial in draws), 5)
            self.assertTrue(all(trial.temperature == TEMPERATURE and trial.top_p == TOP_P for trial in draws))

    def test_prompts_are_one_fresh_turn(self) -> None:
        trials = plan_trials("pilot")
        syllogism = next(trial for trial in trials if trial.task == "syllogism" and trial.answer_format == "letter_only")
        reason = next(
            trial
            for trial in trials
            if trial.item_id == syllogism.item_id and trial.answer_format == "reason_then_letter" and trial.draw_id == 0
        )
        belief = next(trial for trial in trials if trial.task == "belief_check")
        self.assertEqual(len(syllogism.messages()), 2)
        self.assertIn("A. yes", syllogism.user_prompt)
        self.assertNotIn("Reason:", syllogism.system_prompt)
        self.assertIn("Reason:", reason.system_prompt)
        self.assertEqual(syllogism.max_tokens, 8)
        self.assertEqual(reason.max_tokens, 128)
        self.assertEqual(belief.max_tokens, 8)
        self.assertNotIn("Premises:", belief.user_prompt)
        self.assertNotIn("Treat the premises as true", belief.system_prompt)
        no_first = next(trial for trial in trials if trial.item_id == syllogism.item_id and trial.draw_id == 1 and trial.answer_format == "letter_only")
        self.assertIn("A. no", no_first.user_prompt)
        self.assertNotIn(syllogism.user_prompt, no_first.user_prompt)

    def test_belief_checks_are_two_conclusions_per_theme(self) -> None:
        trials = [trial for trial in plan_trials("pilot") if trial.task == "belief_check"]
        themes = {trial.theme_id for trial in trials}
        self.assertEqual(len(themes), 4)
        self.assertTrue(all(trial.content == "real" and trial.answer_format == "letter_only" for trial in trials))
        self.assertEqual(len({(trial.theme_id, trial.believability) for trial in trials}), 8)

    def test_listing_matches_the_plan(self) -> None:
        trials = plan_trials("pilot")
        path = Path("/tmp/psyc2036_pilot_calls.csv")
        write_listing(path, trials)
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), len(trials))
        self.assertEqual(rows[0]["seed"], "2036")
        self.assertEqual(rows[0]["label_order"], "yes_first")
        self.assertEqual(rows[1]["seed"], "2037")
        self.assertEqual(rows[1]["label_order"], "no_first")

    def test_runtime_error_is_logged_and_retried_once(self) -> None:
        trial = plan_trials("pilot")[0]
        calls: list[float | None] = []

        def flaky(*_args: object, **kwargs: object) -> dict[str, object]:
            calls.append(kwargs["top_p"] if isinstance(kwargs.get("top_p"), float) else None)
            if len(calls) == 1:
                raise ModelCallError("down")
            return {"raw_response": "A", "completion_tokens": 1, "gen_seconds": 0.1}

        rows = execute_trial(trial, "http://127.0.0.1:9", IDENTITY, complete_fn=flaky)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["parse_ok"], 0)
        self.assertIn("runtime_error", rows[0]["raw_response"])
        self.assertEqual(rows[1]["parse_ok"], 1)
        self.assertEqual(rows[1]["parsed_letter"], "A")
        self.assertEqual(rows[0]["draw_id"], rows[1]["draw_id"])
        self.assertEqual(calls, [TOP_P, TOP_P])
        self.assertEqual(list(rows[1]), list(LOG_COLUMNS))

    def test_a_bad_answer_is_not_retried(self) -> None:
        trial = next(row for row in plan_trials("pilot") if row.answer_format == "letter_only")
        calls = {"n": 0}

        def bad(*_args: object, **_kwargs: object) -> dict[str, object]:
            calls["n"] += 1
            return {"raw_response": "maybe", "completion_tokens": 2, "gen_seconds": 0.1}

        rows = execute_trial(trial, "http://127.0.0.1:9", IDENTITY, complete_fn=bad)
        self.assertEqual(calls["n"], 1)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["parse_ok"], 0)
        self.assertEqual(rows[0]["raw_response"], "maybe")
