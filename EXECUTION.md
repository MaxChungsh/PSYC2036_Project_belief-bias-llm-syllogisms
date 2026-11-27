# Execution plan

End state: a CogSci PDF on Moodle by 23:59 on 4 December 2026, uploaded on 3 December. Six pages plus references, APA, AI-use statement immediately before the references. The study is the belief-bias population sample in `DESIGN.md`.

The local server stays off unless a run is in progress. Start it only through `scripts/with_model.sh`, which stops it when the command exits. `scripts/stop_model.sh` is the manual off switch.

## Already done

- Protocol, including the 10-draw population sample.
- Theme bank: 4 pilot and 16 main real themes, plus matching nonsense themes. Reading guide: `README.md`.
- Qwen2.5-7B-Instruct Q4_K_M downloaded. Format smoke test parsed 4/4 at temperature 0. That smoke is not study data.
- Material tests pass without loading the model.

## Already done, continued

- Materials check, 15 November 2026. Record: `logs/PROCESS.md`. Checker: `gemini-3.5-flash-lite`, not a participant. Five themes were replaced. Truth labels on the kept bank match the recheck. Validity labels were not taken from the checker, because it converts the invalid EIO-2 conclusion into the valid one, including on nonsense words. The OpenAI key authenticates and has no credits, so it was not the checker.
- Population call plan, 15 November 2026. `logs/call_plan/pilot.csv` has 560 rows and `logs/call_plan/main.csv` has 2,240. Counts match the table in `DESIGN.md`.
- Pilot, freeze, and main run, 16 November 2026. Checkpoint with the numerical tests: `CHECKPOINT.md`. The 128-token cap and the sampling settings stay as frozen.

## Steps

1. **Materials check.** Done. See `logs/PROCESS.md`. Validator answers are not study data.

2. **Population runner.** Done. The plan is in `experiment/schedule.py`. `scripts/run_population.py` sends that plan to a server that is already up; it does not start one. A runtime error is logged and retried once. An unparsed answer is not retried.

3. **Pilot.** Done on 16 November 2026. Log: `logs/runs/pilot_20261116T035826Z.jsonl`. Gates passed: belief check 1.00 versus 0.40, parse failures 0 in both formats, no premise-is-false reasons. Recorded in `logs/PROCESS.md`. Themes and prompts were not edited.

4. **Freeze.** Done on 16 November 2026, ahead of the 22 November date, because the pilot gates had already passed. Note: `FREEZE.md`. Prompt copy: `materials/prompts_frozen.txt`. Later changes are exploratory.

5. **Main run.** Done on 16 November 2026. Log: `logs/runs/main_20261116T043020Z.jsonl`, 2,240 rows. Server off at the end. Scores: `logs/scores/main_20261116T043020Z.json`.

6. **Score.** Numerical tests, reason codes, the two-panel figure, and the results table are done. See `CHECKPOINT.md`. The figure is `logs/scores/acceptance_figure.svg`.

7. **Report, 1–3 December.** Draft from the frozen tests only. Cut to six pages. AI-use statement names this planning and coding help, the Gemini materials check, and that the local model was the instrument rather than an author. Export the anonymous CogSci PDF and check the page count. Upload on 3 December.

## Done means

The PDF reports the letter-only interaction, the reason-format difference, the nonsense logic effect, the label-order check, within-item agreement, the belief-check difference, and the token-length contrast. The log can rebuild those numbers. The server is off. `.env` is not in the upload.
