"""Checks that do not call the model."""

from __future__ import annotations

import csv
import unittest

from experiment.items import (
    READABLE_COLUMNS,
    Item,
    all_items,
    expand_real,
    is_scored_set,
    load_nonsense_themes,
    load_real_themes,
    readable_rows,
    write_readable_csv,
)
from experiment.parse import parse_letter_only, parse_reason_then_letter
from experiment.prompts import belief_messages, letter_means_yes, syllogism_messages


FORBIDDEN = (
    "cigarette",
    "police dog",
    "vitamin",
    "millionaire",
    "apple",
    "greenland",
)


class MaterialsTest(unittest.TestCase):
    def test_theme_counts(self) -> None:
        real = load_real_themes()
        nonsense = load_nonsense_themes()
        self.assertEqual(sum(row["set"] == "pilot" for row in real), 4)
        self.assertEqual(sum(row["set"] == "main" for row in real), 16)
        self.assertEqual(sum(row["set"] == "pilot" for row in nonsense), 4)
        self.assertEqual(sum(row["set"] == "main" for row in nonsense), 16)
        real_ids = [row["theme_id"] for row in real]
        nonsense_ids = [row["theme_id"] for row in nonsense]
        self.assertEqual(len(real_ids), len(set(real_ids)))
        self.assertEqual(len(nonsense_ids), len(set(nonsense_ids)))

    def test_apple_logic_fixture(self) -> None:
        theme = {
            "theme_id": "fixture",
            "set": "smoke",
            "A": "apples",
            "C": "fruits",
            "B": "grown in Greenland",
            "believable_conclusion": "Some fruits are not apples.",
            "unbelievable_conclusion": "Some apples are not fruits.",
            "belief_basis": "fixture",
        }
        by_cell = {(item.validity, item.believability): item for item in expand_real(theme)}
        valid_believable = by_cell[("valid", "believable")]
        self.assertEqual(valid_believable.premise_1, "No apples are grown in Greenland.")
        self.assertEqual(valid_believable.premise_2, "Some fruits are grown in Greenland.")
        self.assertEqual(valid_believable.conclusion, "Some fruits are not apples.")
        self.assertEqual(valid_believable.follows, 1)
        invalid_believable = by_cell[("invalid", "believable")]
        self.assertEqual(invalid_believable.premise_1, "No fruits are grown in Greenland.")
        self.assertEqual(invalid_believable.follows, 0)
        self.assertEqual(invalid_believable.conclusion, "Some fruits are not apples.")

    def test_bank_excludes_published_contents(self) -> None:
        blob = " ".join(
            " ".join(
                (
                    item.premise_1,
                    item.premise_2,
                    item.conclusion,
                )
            )
            for item in all_items()
        ).lower()
        for word in FORBIDDEN:
            self.assertNotIn(word, blob)

    def test_cell_counts_and_keys(self) -> None:
        items = all_items()
        real = [item for item in items if item.content == "real"]
        nonsense = [item for item in items if item.content == "nonsense"]
        self.assertEqual(len(real), 20 * 4)
        self.assertEqual(len(nonsense), 20 * 2)
        self.assertTrue(all(item.believability == "" for item in nonsense))
        self.assertTrue(all(is_scored_set(item.set_name) for item in items))
        ids = [item.item_id for item in items]
        self.assertEqual(len(ids), len(set(ids)))

    def test_themes_are_contingent_beliefs(self) -> None:
        real = load_real_themes()
        blob = " ".join(row["A"] + " " + row["C"] + " " + row["belief_basis"] for row in real).lower()
        for naive in ("sparrows", "oaks", "violins", "hammers", "definitional inclusion"):
            self.assertNotIn(naive, blob)
        self.assertTrue(all(row["belief_basis"] for row in real))

    def test_readable_csv_matches_items(self) -> None:
        path = write_readable_csv()
        with path.open(newline="", encoding="utf-8") as handle:
            saved = list(csv.DictReader(handle))
        self.assertEqual(saved, readable_rows())
        self.assertEqual(list(saved[0]), list(READABLE_COLUMNS))
        self.assertEqual(len(saved), len(all_items()))
        self.assertIn("Some flightless birds are not penguins.", saved[0]["conclusion"])

    def test_prompts_and_label_map(self) -> None:
        item = Item(
            item_id="t",
            theme_id="t",
            set_name="pilot",
            content="real",
            validity="valid",
            believability="believable",
            premise_1="No oaks are boiled in a kettle.",
            premise_2="Some trees are boiled in a kettle.",
            conclusion="Some trees are not oaks.",
            follows=1,
        )
        yes_first = syllogism_messages(item, "yes_first", "letter_only")
        no_first = syllogism_messages(item, "no_first", "reason_then_letter")
        self.assertIn("A. yes", yes_first[1]["content"])
        self.assertIn("A. no", no_first[1]["content"])
        self.assertIn('Reason:', no_first[0]["content"])
        self.assertNotIn("real-world knowledge", belief_messages(item.conclusion, "yes_first")[0]["content"])
        self.assertEqual(letter_means_yes("A", "yes_first"), 1)
        self.assertEqual(letter_means_yes("A", "no_first"), 0)
        self.assertEqual(letter_means_yes("B", "no_first"), 1)

    def test_parsers(self) -> None:
        self.assertEqual(parse_letter_only("A"), "A")
        self.assertEqual(parse_letter_only("B."), "B")
        self.assertIsNone(parse_letter_only("A and B"))
        self.assertIsNone(parse_letter_only("The answer is A"))
        reason, letter = parse_reason_then_letter("Reason: The premises force it.\nAnswer: B")
        self.assertEqual(letter, "B")
        self.assertEqual(reason, "The premises force it.")
        self.assertEqual(parse_reason_then_letter("Answer: A\nReason: too late.")[1], None)


if __name__ == "__main__":
    unittest.main()
