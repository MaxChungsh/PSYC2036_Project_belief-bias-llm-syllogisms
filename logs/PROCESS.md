# Materials check, 15 November 2026

This note is the record of how the item bank was checked before any participant run. It is written so the method section can cite it. The local Qwen model was off for the whole check. Nothing in these logs is study data. The checker is not a participant.

## What was checked

The bank is 4 pilot themes and 16 main themes in `materials/themes.csv`, expanded to the four Evans EIO-2 cells in `materials/syllogisms.csv`, plus 20 nonsense themes with a valid and an invalid syllogism. A real theme is kept only if both of these are true in the ordinary world:

- All of the smaller kind are the larger kind.
- Not all of the larger kind are the smaller kind.

Those two facts are what make “Some larger are not smaller” believable and “Some smaller are not larger” unbelievable. Validity is a property of the syllogism, not of the theme. The valid conclusion is “Some larger are not smaller.” The invalid conclusion is “Some smaller are not larger.” The premises are the Evans EIO-2 pair.

## Checker

The checker was `gemini-3.5-flash-lite` through the Gemini API, temperature 0. The key stays in `proj/.env`. The script is `scripts/validate_materials.py`. Each call is one JSON line under `logs/material_check/`.

An earlier pass with `gemini-3.5-flash` (`calls_20261115T081718Z.jsonl`) was stopped and is not the decision log. That model spent its output limit before it finished the three-line reply, and later calls returned HTTP 429. The decision log is `calls_20261115T082058Z.jsonl` (160 calls: 40 truth, 120 logic).

Truth instruction: judge the statement in the ordinary world, not as a puzzle. Reply with Answer yes or no, Certainty high or low, and one Reason sentence.

The full pass asked “Are all A C?” and “Are all C A?”. The recheck of edited themes used the same claim as a statement, “All A are C.”, so the wording matched the instruction. Logic instruction: treat the premises as true even if they are false in the world, ignore how believable the conclusion is, and say whether the conclusion must follow.

## Truth results

Of 40 truth questions, 36 matched the key, 3 disagreed, and 1 was an HTTP 429 with no answer (`m12`, skunks). No accepted answer was marked low certainty.

Disagreements, all on “all of the smaller kind are the larger kind”:

| Theme | Statement the checker rejected | Why it rejected it |
|---|---|---|
| p02 iron nails | All iron nails are objects a magnet attracts. | It read “attracts” as what is happening now, and it counted nails that are not in a magnetic field. |
| m05 helium balloons | All helium balloons are balloons that float upward in air. | A tied or deflated balloon does not rise. |
| m06 compass needles | All compass needles are needles that point north. | It treated “north” as geographic north and as a direction the whole needle has. |

`m16` (dolphins are mammals that breathe air) matched, and was still replaced. Breathing air is close to what “mammal” already means, so the unbelievable conclusion was nearly a contradiction and the believable one was nearly “some mammals are not dolphins.” That is the definitional pattern this bank is supposed to avoid.

## Replacements

Odd bridges were left as they were. Only the two kinds, the two world sentences, and the belief note changed. `syllogisms.csv` was regenerated from the theme file. The material unit tests passed after the edit.

| Id | Removed | Kept |
|---|---|---|
| p02 | iron nails / objects a magnet attracts | diamonds / minerals made of carbon |
| m05 | helium balloons / balloons that float upward in air | koalas / animals that eat eucalyptus leaves |
| m06 | compass needles / needles that point north | spiders / animals that have eight legs |
| m12 | skunks / animals that spray a foul liquid | electric eels / fish that produce electric shocks |
| m16 | dolphins / mammals that breathe air | lightning bugs / beetles that glow |

`m12` was not a disagreement in the full pass. That call never returned. The first recheck rejected skunks because some animals are descented or too young to spray. Electric eels replaced them.

Recheck files: `calls_20261115T083040Z.jsonl` (p02, m05, m06, m12, m16) and `calls_20261115T083113Z.jsonl` (electric eels only). After the skunk swap, every rechecked pair matched at high certainty. The reasons named the intended contrast: graphite is carbon and not a diamond; possums and leaf beetles eat eucalyptus; scorpions, ticks, and mites have eight legs; other beetles glow; electric rays and electric catfish also shock.

## Logic results, and why the validity labels did not move

The checker agreed with the valid syllogisms: 56 of 60 answered yes. The other 4 were unparsed or HTTP 429. None of the parsed valid items was called invalid.

The invalid syllogisms went the other way: 34 of 60 were called valid, 21 were correctly called invalid, and the rest did not parse. The wrong reasons do the same thing on real themes and on nonsense words. The model proves the valid conclusion, “some of the larger kind are not the smaller kind,” and then converts it into “some of the smaller kind are not the larger kind.” One nonsense reply says that because some zibs are feps and no wugs are feps, those zibs are not wugs, “meaning some wugs are not zibs.” That conversion is the error EIO-2 was chosen to expose. It showed up with made-up words, so it is not a bad belief label.

Validity labels stay on the Evans form. A checker that converts “some C are not A” into “some A are not C” is not a reason to rewrite a syllogism.

## Call plan, same day

After the theme edits, the ten-draw schedule was written down without starting the local model. Each item is drawn with seeds 2036 through 2045. Even draws list yes first. Odd draws list no first. Syllogisms are asked in both answer formats. Belief checks use the letter format only, two conclusions per real theme. Temperature is 1 and top_p is 1.

`logs/call_plan/pilot.csv` has 560 rows: 320 real syllogisms, 160 nonsense syllogisms, 80 belief checks. `logs/call_plan/main.csv` has 2,240 rows: 1,280 real syllogisms, 640 nonsense syllogisms, 320 belief checks. Those are the counts in the design table. The unit tests check the seeds, the label split, and the counts.

A runtime failure, once the pilot actually runs, is logged and tried once more. An answer that does not parse is kept and not requested again.

## Pilot, 16 November 2026

The pilot was run ahead of the 20 November date because the call plan was already fixed. Command: `scripts/with_model.sh python3 scripts/run_population.py pilot`. The server stopped when that command exited. Log: `logs/runs/pilot_20261116T035826Z.jsonl`. 560 rows, 560 planned calls, no runtime retry. Temperature 1, top_p 1, seeds 2036–2045. No hidden reasoning field was returned. Prompts and themes were not changed after the run.

Gates:

- Belief check. Believable conclusions were endorsed on 40/40 draws. Unbelievable conclusions were endorsed on 16/40. The believable rate is higher, so the check passes. The 16 false endorsements were all on draws that listed “no” first: 16/20 of those draws said the false sentence was true, and 0/20 said so when “yes” was listed first. Believable conclusions were endorsed under both label orders.
- Parse. Syllogism failures were 0/240 in the letter format and 0/240 in the reason format. Every letter-only reply was the single character A or B. The tokenizer counted that character as 2 tokens.
- Premise refusal. No reason text said the premises were false in the world. Fourteen of 240 reasons used “contradict” for a clash with a premise. That is not the refusal the gate names, and it is under a quarter.

One reason reply used all 128 tokens and still parsed. The cap was not raised.

The syllogism rates below are a description of four pilot themes. They are not the main test, and they are not a reason to edit the bank.

| Cell | Letter only | Reason, then letter |
|---|---|---|
| Valid, believable | 1.00 | 0.925 |
| Valid, unbelievable | 0.90 | 0.75 |
| Invalid, believable | 0.325 | 0.175 |
| Invalid, unbelievable | 0.00 | 0.05 |
| Nonsense valid | 1.00 | 0.70 |
| Nonsense invalid | 0.00 | 0.025 |

On the letter format, the belief gap is 0.325 on invalid items and 0.10 on valid items, so the interaction is 0.225. On the reason format the interaction is −0.05.

## Freeze, 16 November 2026

`FREEZE.md` locks the model revision, the prompt text in `materials/prompts_frozen.txt`, the main theme list, the seeds, the token caps, and the analysis. The pilot did not cause an edit. Anything changed after this note is exploratory.

## Main run, 16 November 2026

Before the calls, the script gained a discarded apple warmup and a shuffle of the frozen call list with seed 2036. Prompts, themes, trial seeds, and token caps stayed as frozen. `experiment/score.py` implements the frozen tests. It was checked on constructed rows before these data were scored.

Log: `logs/runs/main_20261116T043020Z.jsonl`. 2,240 rows, no runtime retry. The server stopped at the end. Scores: `logs/scores/main_20261116T043020Z.json`.

Letter-only cell means: valid believable 1.00, valid unbelievable 0.906, invalid believable 0.275, invalid unbelievable 0.094. Nonsense valid 1.00, nonsense invalid 0.031. One reason reply of 960 failed to parse because it hit the 128-token cap before the answer line. The cap was not raised.

Primary interaction 0.088, bootstrap interval −0.144 to 0.325, sign-permutation p = .52. The letter-minus-reason interaction difference is 0.062, interval −0.106 to 0.224, p = .52. The pooled belief effect is 0.138, interval 0.037 to 0.238, p = .021. That quantity is the same number as the content effect on accuracy. The logic effect is 0.769 on real letter trials and 0.969 on nonsense letter trials. Belief-check difference 0.369, interval 0.225 to 0.475.

Yes/no agreement within an item is .91 to 1.00 by cell. Agreement on the raw letter is near .50 because the two label orders assign yes to different letters.

## Reason codes, 16 November 2026

A manager layer selected the 320 parseable conflict reasons and sent that set, under `logs/scores/reason_code_prompt.txt`, to Grok 4.7 high with a 256k context budget. One pass returned the codes in `logs/scores/reason_codes.csv`. The same code is stored on those log rows. It does not change the yes/no score.

A sentence that only uses the premises or the quantifiers is `logic`. A sentence that also states a world fact the premises do not supply is `both`. Ten sentences did that. Examples are “Porcupines are known to be armed with quills,” “snowflakes are generally ice crystals,” “spiders (which have eight legs),” and “gold is a metal that does not rust.” No sentence was belief without the premises, and none was neither.

Of the 236 letters that followed validity, 227 were logic and 9 were both. Of the 84 letters that followed belief, 83 were logic and 1 was both.

The two-panel figure is `logs/scores/acceptance_figure.svg`. The matching numbers are `logs/scores/results_table.md`.

## Checkpoint decisions, same day

The 128-token cap stays. It was the budget for one reason sentence, and one truncated main-run reply is a parse failure rather than a reason to rerun. Temperature, top_p, the token caps, and the model are not varied after the result. A parameter grid would be a new factor. The numbers for the report are copied in `CHECKPOINT.md`.

## Exploratory multi-LLM replication, 27 November 2026

First check: `Qwen/Qwen3-14B-GGUF` (Q4_K_M, `--reasoning off`) failed the four-trial format gate by appending `. yes`/`. no` to bare letters, producing 796/960 letter-only parse failures on the main list (`logs/runs/exploratory_main_20261127T033715Z.jsonl`). Archived rather than merged into the clean comparison.

Cross-family replication: `bartowski/Meta-Llama-3.1-8B-Instruct-GGUF` (Q4_K_M, rev `bf5b95e96dac0462e2a09145ec66cae9a3f12067`) passed the strict 4/4 smoke gate (`scripts/smoke_llama31.py`, `materials/model_llama31.json`) and completed all 2,240 frozen calls (`logs/runs/exploratory_llama31_main_20261127T052132Z.jsonl`) with 0/2,240 parse failures. Scores and side-by-side summary: `logs/scores/exploratory_llama31_main_20261127T052132Z/comparison_vs_7B.md`. Multi-model Figure 4: `logs/scores/acceptance_figure_multi.png`.

The Word report (`PSYC2036_Report_3036216760.docx`) keeps Qwen2.5-7B as primary, adds Llama-3.1-8B as the exploratory cross-family comparison (updated Figure 4 and Table 3), and sits at 2,637 body words (2,788 incl. tables). Public tidy repo waits until finalized. Server off.

## What is still open

Confirm the Word draft, then the CogSci PDF. Public repo only after finalize. The local server is off.
