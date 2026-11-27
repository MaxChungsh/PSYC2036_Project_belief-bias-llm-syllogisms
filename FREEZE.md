# Freeze note, 16 November 2026

The pilot passed. Main data collection uses this note. A later change to the model, prompts, themes, seeds, token caps, or the analysis below is exploratory and has to be labeled as such in the report.

## Model

- Repository: `Qwen/Qwen2.5-7B-Instruct-GGUF`
- Revision: `bb5d59e06d9551d752d08b292a50eb208b07ab1f`
- Quantization: Q4_K_M, two shards
- Base model: Qwen2.5-7B-Instruct
- llama.cpp: 1.0.0 (build b12359-b1b770d90)
- Reasoning: off
- Context: 2048, one slot, slot-prompt similarity 0, GPU layers 99
- Chat template: `materials/chat_template.jinja`. The trial system message replaces the template’s default Qwen line.
- Each call is a new message list. An unchanged prompt prefix may stay in the KV cache. The previous answer is not sent.

Population settings, which override the server’s temperature-0 default: temperature 1, top_p 1, seeds 2036 through 2045. Max new tokens: 8 for letter-only and for belief checks, 128 for reason-then-letter. Those caps stay fixed after the pilot, including the one reason reply that used all 128 tokens.

## Prompts

The text is copied in `materials/prompts_frozen.txt`. Letter-only and reason-then-letter share the system text about treating the premises as true. The belief check drops that sentence and asks whether the conclusion is true in the real world. No few-shot examples, no role, no persona, no self-consistency, no tree of thoughts.

## Themes

Pilot themes stay out of the main tests: p01 penguins, p02 diamonds, p03 dry-ice chunks, p04 whales, and nonsense n01–n04.

Main real themes, m01–m16: salmon, avocados, pythons, gold pieces, koalas, spiders, Venus flytraps, porcupines, cuttlefish, pufferfish, quartz crystals, electric eels, cows, snowflakes, coconuts, lightning bugs. The full rows are `materials/themes.csv`.

Main nonsense themes are n05–n20 in `materials/nonsense_themes.csv`.

The call list is `logs/call_plan/main.csv`: 1,280 real syllogisms, 640 nonsense syllogisms, 320 belief checks.

Before any main call, two collection details were added. They do not change the trials, the prompts, the seeds on those trials, or the tests. The model is given one discarded warmup on the excluded apple syllogism, and that reply is not in the study log. The 2,240 calls are then shuffled with seed 2036, so format, label order, and theme are mixed through time rather than blocked. `experiment/score.py` implements the tests below and was checked on constructed rows, not on the main data.

## What the pilot settled

Log: `logs/runs/pilot_20261116T035826Z.jsonl`. Gates passed, so nothing above was edited after those calls. Believable conclusions were endorsed more often than unbelievable ones (1.00 versus 0.40). Parse failures were 0 in both syllogism formats. No reason said the premises were false in the world.

Two limits are recorded here so the main write-up does not treat them as surprises. They do not change the tests. On the letter format, valid items sat near the ceiling, so the valid belief gap has little room. On the belief check, the false endorsements were concentrated on draws that listed “no” first. The label-order check in the analysis below is the place those patterns are scored.

## Analysis

This is the analysis section of `DESIGN.md` as of this freeze.

Compute, for each item, the proportion of parseable yes answers across its 10 draws. That proportion already pools the two label orders, five draws each. Then average the item rates up to the theme. Themes with a cell that has zero parseable answers are dropped from tests that need that cell, and the drop count is reported.

Definitions, all on theme means:

- Belief effect on invalid = P(yes | invalid, believable) − P(yes | invalid, unbelievable)
- Belief effect on valid = P(yes | valid, believable) − P(yes | valid, unbelievable)
- Interaction = belief effect on invalid − belief effect on valid
- Logic effect = mean P(yes | valid) − mean P(yes | invalid)
- Content effect on accuracy = accuracy when belief agrees with validity − accuracy when they conflict. Agreement cells are valid-believable and invalid-unbelievable.

Primary test, letter-only format only: one-sample permutation test on the 16 theme-level interactions, two-sided, 10,000 shuffles of the sign, alpha 0.05. Report the mean interaction and a bootstrap 95% interval over themes (10,000 resamples).

Second test, same method: for each theme, letter-only interaction minus reason-then-letter interaction. The deliberation account predicts a positive difference. The rationalization account predicts a difference near zero. Compute the reason-code shares either way.

Secondary, in this order, same permutation method, computed on the letter-only format unless noted, and reported whether or not the primary test is significant:

1. Real-content belief effect, pooled over validity.
2. Real-content logic effect.
3. Nonsense logic effect, letter-only and reason-then-letter separately.
4. Label-order check: P(choose the first option) against 0.5, and the belief effect computed separately for each label order. Also mean within-item agreement by cell.
5. Belief-check difference: P(true | believable) − P(true | unbelievable).
6. Reason-format length, real words, parseable trials: for each theme, mean completion tokens on conflict cells minus mean completion tokens on agreement cells. Run the same contrast on gen_seconds. Letter-only trials contribute a median completion-token count.

No optional stopping. No extra cells after the main result. No significance test on individual items. No change to max_tokens after seeing lengths. Pilot themes never enter these tests.

Reason codes, applied by hand to parseable reason texts on conflict trials: logic, belief, both, or neither. The code does not change the yes/no score.
