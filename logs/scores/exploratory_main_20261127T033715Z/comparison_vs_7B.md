# Exploratory multi-LLM comparison (Qwen3-14B vs frozen Qwen2.5-7B)

Same frozen themes, prompts, seeds, shuffle, token caps, and parse rules. Primary claim stays on the 7B log. The 14B run is labeled exploratory.

## Collection

| | Qwen2.5-7B-Instruct Q4_K_M | Qwen3-14B Q4_K_M |
|---|---|---|
| Log | `logs/runs/main_20261116T043020Z.jsonl` | `logs/runs/exploratory_main_20261127T033715Z.jsonl` |
| Rows | 2240 | 2240 |
| Role | primary | exploratory_replication |

## Frozen parse

| Quantity | 7B | 14B |
|---|---|---|
| Letter-only unparseable | 0 / 960 | 796 / 960 |
| Reason-format unparseable | 1 / 960 | 0 / 960 |
| Belief-check difference | 0.369 (p = .0002) | 0.625 (p = .0015) |
| Letter-only interaction | 0.088 (p = .52) | not interpretable under frozen parse (only 164 parseable replies; all bare “A”) |

Failed 14B letter-only replies were almost entirely `A. yes`, `B. yes`, `A. no`, or `B. no`. The appended word always matched the letter’s mapped yes/no (0 mismatches of 796).

## Relaxed letter parse (exploratory sensitivity only)

Accept `A`/`B` optionally followed by `. yes` / `. no`. Does not change the frozen primary analysis.

| Quantity | 7B (frozen) | 14B (relaxed letter) |
|---|---|---|
| Letter-only interaction | 0.088 (p = .52) | −0.088 (p = .48) |
| Pooled belief effect | 0.138 (p = .021) | −0.044 (p = .48) |
| Real logic effect | 0.769 | 0.138 |
| Nonsense logic (letter) | 0.969 | 0.556 |
| Invalid believable (letter) | 0.275 | 0.819 |
| Invalid unbelievable (letter) | 0.094 | 0.906 |
| Invalid believable (reason) | 0.194 | 0.481 |
| Invalid unbelievable (reason) | 0.038 | 0.562 |

## Takeaway

Under the locked letter-only parse, the larger Qwen3-14B model mostly failed format compliance by appending the word yes/no after the letter. When those replies are scored with a one-character letter extract, validity separation collapses relative to the 7B primary run, and the belief-by-validity interaction remains near zero. The belief check still separated believable from unbelievable conclusions.
