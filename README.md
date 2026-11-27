# Belief bias in local instruction-tuned LLMs (syllogisms)

Reproducible materials for a belief-bias syllogism study with simulated LLM participants.

- **Primary model:** Qwen2.5-7B-Instruct (Q4_K_M) — frozen main analysis
- **Exploratory cross-family replication:** Llama-3.1-8B-Instruct (Q4_K_M; 0 parse failures)
- **Screened-out format check (archived for transparency):** Qwen3-14B (Q4_K_M, reasoning off) failed the letter-only format gate

Protocol: Evans EIO-2 syllogisms, letter-only vs reason-then-letter prompts, belief check, label-order control, theme-level sign permutation tests. See `DESIGN.md`, `FREEZE.md`, and `FREEZE_EXPLORATORY.md`.

## Layout

| Path | Contents |
|---|---|
| `materials/` | Themes, nonsense themes, expanded `syllogisms.csv`, frozen prompts, model identity JSON |
| `experiment/` | Item expansion, prompts, runner, parse, schedule, frozen scoring |
| `scripts/` | Serve / smoke / collect / score / figure scripts |
| `tests/` | Unit tests for materials, schedule, and scoring |
| `logs/call_plan/` | Planned pilot and main call lists |
| `logs/runs/` | Raw JSONL logs (pilot, primary main, Llama exploratory, Qwen3 archived fail run) |
| `logs/scores/` | Tables, reason codes, acceptance figures, multi-model figure |
| `smoke/` | Last smoke outputs for each model |

## How to read the stimuli

Open `materials/syllogisms.csv` first. Each row is one syllogism. `themes.csv` and `nonsense_themes.csv` are the shorter sources. The model never sees those files; it sees one syllogism at a time via the frozen prompts in `materials/prompts_frozen.txt`.

## Reproduce scoring (no model required)

```bash
python3 -m unittest discover -s tests -v
python3 scripts/score_run.py logs/runs/main_20261116T043020Z.jsonl
python3 scripts/make_figure.py
python3 scripts/make_multi_figure.py
```

## Reproduce collection (local llama.cpp + Metal)

Requires `llama-server` on PATH and enough disk for the GGUF weights (downloaded on first run).

```bash
# Primary Qwen2.5-7B smoke
scripts/with_model.sh python3 -u scripts/smoke_test.py

# Exploratory Llama-3.1-8B smoke (must pass 4/4)
SERVE_SCRIPT=scripts/serve_model_llama31.sh \
  scripts/with_model.sh python3 -u scripts/smoke_llama31.py

# Full main collection (primary)
scripts/with_model.sh python3 -u scripts/run_population.py main

# Full main collection (Llama exploratory)
SERVE_SCRIPT=scripts/serve_model_llama31.sh \
  scripts/with_model.sh python3 -u scripts/run_population.py main \
  --model-json materials/model_llama31.json \
  --tag exploratory_llama31
```

Stop the server when idle: `scripts/stop_model.sh`.

## Key logs

| Role | File |
|---|---|
| Pilot | `logs/runs/pilot_20261116T035826Z.jsonl` |
| Primary main (Qwen2.5-7B) | `logs/runs/main_20261116T043020Z.jsonl` |
| Exploratory (Llama-3.1-8B) | `logs/runs/exploratory_llama31_main_20261127T052132Z.jsonl` |
| Archived fail (Qwen3-14B format gate) | `logs/runs/exploratory_main_20261127T033715Z.jsonl` |

Side-by-side notes: `logs/scores/exploratory_llama31_main_20261127T052132Z/comparison_vs_7B.md` and `logs/scores/exploratory_main_20261127T033715Z/comparison_vs_7B.md`.

## Figures

- Primary two-panel acceptance figure: `logs/scores/acceptance_figure.png`
- Multi-model figure (Qwen vs Llama): `logs/scores/acceptance_figure_multi.png`
- Method approach diagrams: `logs/scores/approach_*.png`

## Notes

- No API keys or `.env` files are included.
- Named course report Word/PDF drafts are not included.
- The primary claim in the write-up rests on the frozen Qwen2.5-7B analysis; Llama is exploratory; Qwen3 is archived transparency only.
