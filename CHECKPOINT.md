# Checkpoint, 16 November 2026

Status after the main run. The protocol remains `FREEZE.md`. This file does not change it. The local model is off.

## Where the work stands

| Step | State | Record |
|---|---|---|
| Themes, prompts, call plan | Frozen | `FREEZE.md`, `materials/prompts_frozen.txt` |
| Materials check | Done, 15 November | `logs/PROCESS.md` |
| Pilot, 560 calls | Done, gates passed | `logs/runs/pilot_20261116T035826Z.jsonl` |
| Main run, 2,240 calls | Done | `logs/runs/main_20261116T043020Z.jsonl` |
| Frozen numerical tests | Computed | `logs/scores/main_20261116T043020Z.json` |
| Reason codes | Coded, 16 November | `logs/scores/reason_codes.csv` |
| Figure and CogSci PDF | Not started | Due in the 1–3 December writing window |

Main collection used temperature 1, top_p 1, seeds 2036–2045, and the token caps of 8 and 128. One discarded apple warmup is not in the study log. The 2,240 calls were shuffled with seed 2036. No row is a runtime retry. Letter-only parse failures were 0 of 960. Reason-format parse failures were 1 of 960: that reply hit 128 tokens before the answer line.

## What the main tests say

Sixteen themes, no theme dropped. Intervals are bootstrap 95% intervals over themes. Tests are two-sided sign permutations, 10,000 shuffles.

| Test | Estimate | Interval | p |
|---|---|---|---|
| Letter-only interaction (primary) | 0.088 | −0.144 to 0.325 | .52 |
| Letter interaction minus reason interaction | 0.062 | −0.106 to 0.224 | .52 |
| Pooled belief effect, letter only | 0.138 | 0.037 to 0.238 | .021 |
| Logic effect, real, letter only | 0.769 | 0.650 to 0.875 | < .0001 |
| Logic effect, nonsense, letter only | 0.969 | 0.906 to 1.000 | < .0001 |
| Logic effect, nonsense, reason format | 0.669 | 0.575 to 0.750 | < .0001 |
| Belief-check difference | 0.369 | 0.225 to 0.475 | .0002 |
| Conflict-minus-agreement reason tokens | 0.91 | −1.62 to 3.28 | .49 |

The content effect on accuracy equals the pooled belief effect. Report it once. The belief effect did not flip sign across label orders: 0.113 when yes was listed first (p = .086) and 0.163 when no was listed first (p = .034). On real letter trials the first option was chosen at .55 (p = .008). On nonsense letter trials that rate was .52 (p = 1.00).

Letter-only cell means: valid believable 1.00, valid unbelievable .906, invalid believable .275, invalid unbelievable .094. Nonsense valid 1.00, invalid .031. Yes/no agreement within an item is .91 to 1.00. Raw-letter agreement is near .50 because the label swap assigns yes to different letters. Use the yes/no figure in the report.

## Decisions held at this checkpoint

The 128-token cap stays. It is the budget for the one requested sentence, set before any lengths were seen. One truncated reply is reported as a parse failure and is not a reason to raise the cap or rerun.

Temperature, top_p, the token caps, and the model stay at the frozen values. A grid over those settings would be a new factor, run after the result, and it does not separate belief, logic, and a label artifact. A later second model would be a replication, labeled exploratory, and kept out of these tests.

## Reason codes

A manager layer pulled the 320 parseable conflict reasons out of the main log and sent them, with `logs/scores/reason_code_prompt.txt`, to Grok 4.7 high (256k context) in one labeling pass. The returned code is in `logs/scores/reason_codes.csv` and in `reason_code` on those log rows. The pass does not change `parsed_yes`.

A reason is `logic` when it uses only the premises or the quantifiers. It is `both` when it also states a category fact that the premises do not give, such as “porcupines are known to be armed with quills” or “gold does not rust.” No reason was belief alone, and none was neither.

| Letter followed | n | Logic | Both |
|---|---|---|---|
| Validity | 236 | 227 (96.2%) | 9 (3.8%) |
| Belief | 84 | 83 (98.8%) | 1 (1.2%) |

The rationalization pattern would put belief language with belief-following answers and logic language with validity-following answers. Here both kinds of answer are almost entirely logic language.

## Figure

`logs/scores/acceptance_figure.svg` has the two panels. `logs/scores/results_table.md` has the cell means, both interactions, the unparseable rates, the belief-check difference, and the token and generation-time contrasts.

## Exploratory multi-LLM replication (27 November 2026)

Labeled exploratory. Does not replace the primary 7B tests. Protocol addendum: `FREEZE_EXPLORATORY.md`.

| Step | State | Record |
|---|---|---|
| Cross-family model | Llama-3.1-8B-Instruct Q4_K_M (4/4 smoke gate) | `materials/model_llama31.json` |
| Full main mirror, 2,240 calls | Done (0 / 2,240 parse fails) | `logs/runs/exploratory_llama31_main_20261127T052132Z.jsonl` |
| Scores + multi-model Figure 4 | Done | `logs/scores/exploratory_llama31_main_20261127T052132Z/`, `logs/scores/acceptance_figure_multi.png` |
| Side-by-side vs 7B | Done | `logs/scores/exploratory_llama31_main_20261127T052132Z/comparison_vs_7B.md` |
| Screened-out format check | Qwen3-14B (`--reasoning off`, 796/960 letter parse fail) | `logs/runs/exploratory_main_20261127T033715Z.jsonl` |

Llama-3.1-8B-Instruct results under frozen rules: 0/960 letter parse fails, 0/960 reason parse fails, 0/320 belief-check parse fails. Belief check 0.350 (p = .003). Valid cells off ceiling (VB .59, VU .43; IB .41, IU .32); letter-only interaction −0.069 (95% CI [−0.175, +0.044], p = .29); pooled belief 0.128 (p = .014); real logic 0.147 (p = .0001); nonsense logic jumped from 0.044 (p = .26) in letter-only to 0.275 (p = .0001) in reason-then-letter.

## Draft paper (full draft)

`PSYC2036_Report_3036216760.docx` follows the CogSci template (2,637 body words; 2,788 incl. tables — comfortably under the 3,000-word / 6-page cap). Includes updated two-model Figure 4 (`acceptance_figure_multi.png`) and 5-column APA Table 3 (3.15" width). Pre-exploratory backup: `PSYC2036_Report_3036216760_pre_exploratory.docx`.

## Still open

Confirm the Word draft, verify the six-page layout in Word, export the CogSci PDF for Moodle upload, then (only after you say it is finalized) prepare the tidy public repo.
