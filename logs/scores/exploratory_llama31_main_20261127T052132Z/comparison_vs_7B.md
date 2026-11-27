# Exploratory cross-family comparison: Llama-3.1-8B-Instruct vs. frozen Qwen2.5-7B-Instruct

Same frozen themes, prompts, seeds (2036–2045), temperature 1, top_p 1, execution shuffle, token caps (8 / 128 / 8), and parse rules. Primary claim remains on Qwen2.5-7B-Instruct; Llama-3.1-8B-Instruct is labeled exploratory.

## Collection & Format Gate

| | Qwen2.5-7B-Instruct (primary) | Llama-3.1-8B-Instruct (exploratory) |
|---|---|---|
| Repo | `Qwen/Qwen2.5-7B-Instruct-GGUF` (Q4_K_M) | `bartowski/Meta-Llama-3.1-8B-Instruct-GGUF` (Q4_K_M) |
| Revision | `bb5d59e06d9551d752d08b292a50eb208b07ab1f` | `bf5b95e96dac0462e2a09145ec66cae9a3f12067` |
| Log | `logs/runs/main_20261116T043020Z.jsonl` | `logs/runs/exploratory_llama31_main_20261127T052132Z.jsonl` |
| Rows / Retries | 2,240 / 0 | 2,240 / 0 |
| Smoke gate | 4 / 4 passed | 4 / 4 passed |
| Letter-only parse fail | 0 / 960 | 0 / 960 |
| Reason-format parse fail | 1 / 960 | 0 / 960 |
| Belief-check parse fail | 0 / 320 | 0 / 320 |

*(Earlier check: `Qwen3-14B` with `--reasoning off` failed the 4-trial smoke gate by appending `yes`/`no` after the letter, and produced 796/960 letter-only parse failures; archived in `logs/runs/exploratory_main_20261127T033715Z.jsonl`.)*

## Frozen Tests (16 themes, 10,000 sign permutations, 10,000 bootstrap resamples)

| Quantity | Qwen2.5-7B-Instruct | Llama-3.1-8B-Instruct |
|---|---|---|
| Letter-only interaction (primary) | 0.088 [−0.144, +0.325], p = .52 | −0.069 [−0.175, +0.044], p = .29 |
| Reason-format interaction | 0.026 | −0.019 |
| Letter minus reason interaction | 0.062 [−0.106, +0.224], p = .52 | −0.050 [−0.163, +0.062], p = .48 |
| Pooled belief / content effect (letter) | 0.138 [0.037, 0.238], p = .021 | 0.128 [0.047, 0.212], p = .014 |
| Real logic effect (letter) | 0.769 [0.650, 0.875], p < .0001 | 0.147 [0.106, 0.188], p = .0001 |
| Real logic effect (reason) | 0.618 [0.544, 0.693], p < .0001 | 0.116 [0.053, 0.181], p = .0038 |
| Nonsense logic effect (letter) | 0.969 [0.906, 1.000], p < .0001 | 0.044 [−0.012, 0.106], p = .26 |
| Nonsense logic effect (reason) | 0.669 [0.575, 0.750], p < .0001 | 0.275 [0.188, 0.356], p = .0001 |
| Belief-check difference | 0.369 [0.225, 0.475], p = .0002 | 0.350 [0.175, 0.513], p = .0031 |
| First-option deviation (real / nonsense) | +0.050 (p = .008) / +0.016 (p = 1.00) | −0.080 (p = .0002) / −0.003 (p = 1.00) |
| Belief effect by label (yes-first / no-first) | 0.113 (p = .086) / 0.163 (p = .034) | 0.194 (p = .014) / 0.062 (p = .10) |
| Within-item yes/no agreement | .91 to 1.00 | .53 to .69 |

## Cell Means: Theme-mean P(yes)

| Cell | Qwen Letter | Qwen Reason | Llama Letter | Llama Reason |
|---|---:|---:|---:|---:|
| Valid, believable | 1.00 | .80 | .59 | .47 |
| Valid, unbelievable | .91 | .67 | .43 | .37 |
| Invalid, believable | .28 | .19 | .41 | .34 |
| Invalid, unbelievable | .09 | .04 | .32 | .26 |
| Nonsense valid | 1.00 | .73 | .55 | .59 |
| Nonsense invalid | .03 | .06 | .51 | .32 |

## Key Takeaways

1. **Non-interactive belief pull replicates across families—even off ceiling.** Llama-3.1-8B reproduced the pooled belief shift (0.128 vs. 0.138) and belief check (0.350 vs. 0.369), yet with valid cells well below ceiling (.59 / .43), its letter-only interaction was −0.069 (95% CI [−0.175, +0.044]), ruling out the classic human +0.28 interaction.
2. **Sharp cross-model dissociation on validity transfer and required reasoning.** Qwen separated valid from invalid strongly on bare-letter nonsense (0.969) and dropped when writing a reason (0.669); Llama sat near chance on bare-letter nonsense (0.044) and jumped six-fold when forced to write one reason (0.275, p = .0001).
