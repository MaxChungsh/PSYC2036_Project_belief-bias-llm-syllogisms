# Exploratory multi-LLM addendum

Dated for the cross-family replication. Does **not** change `FREEZE.md`.

## Why this exists

The course awards higher marks for a well-designed comparison across more than one LLM. The frozen primary participant remains Qwen2.5-7B-Instruct (Q4_K_M). The second model is an exploratory cross-family replication on the exact same frozen materials, prompts, seeds, shuffle, caps, and parse rules, labeled exploratory in the report.

## Models checked

1. **Cross-family exploratory model (passed 4/4 smoke gate):**
   - Repository: `bartowski/Meta-Llama-3.1-8B-Instruct-GGUF`
   - Revision: `bf5b95e96dac0462e2a09145ec66cae9a3f12067`
   - Quantization: Q4_K_M (`Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf`)
   - Server script: `scripts/serve_model_llama31.sh`
   - Smoke gate: `scripts/smoke_llama31.py` (4/4 passed)
   - Identity file: `materials/model_llama31.json`
   - Main log: `logs/runs/exploratory_llama31_main_20261127T052132Z.jsonl` (2,240 rows, 0 parse failures)

2. **Screened-out format check (archived, not merged into clean comparison):**
   - `Qwen/Qwen3-14B-GGUF` (Q4_K_M, `--reasoning off`) failed the 4-trial format gate by appending `. yes`/`. no` to bare letters (796/960 letter-only parse failures on the main list). Archived in `logs/runs/exploratory_main_20261127T033715Z.jsonl`.

## Held constant (same as freeze)

- Themes and nonsense themes for the main set (16 real + 16 nonsense)
- Prompts in `materials/prompts_frozen.txt`
- Seeds 2036–2045, temperature 1, top_p 1
- Max tokens 8 / 128 / 8
- Execution shuffle seed 2036, discarded apple warmup
- Parse rules and `experiment/score.py` tests
- Held out of the primary 7B permutation tests
