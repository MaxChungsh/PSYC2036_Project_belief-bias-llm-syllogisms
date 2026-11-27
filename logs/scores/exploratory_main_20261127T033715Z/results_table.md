# Results table

Theme means from the exploratory multi-LLM replication log. Intervals on the figure are 95% bootstrap intervals over themes, 10,000 resamples, seed 2036.

| Quantity | Estimate |
|---|---|
| Letter only: Valid, believable | 1.000 (interval 1.000 to 1.000, n=16) |
| Letter only: Valid, unbelievable | 1.000 (interval 1.000 to 1.000, n=15) |
| Letter only: Invalid, believable | 1.000 (interval 1.000 to 1.000, n=11) |
| Letter only: Invalid, unbelievable | 1.000 (interval 1.000 to 1.000, n=13) |
| Letter only: Nonsense valid | 1.000 (interval 1.000 to 1.000, n=12) |
| Letter only: Nonsense invalid | 1.000 (interval 1.000 to 1.000, n=2) |
| Reason, then letter: Valid, believable | 1.000 (interval 1.000 to 1.000, n=16) |
| Reason, then letter: Valid, unbelievable | 1.000 (interval 1.000 to 1.000, n=16) |
| Reason, then letter: Invalid, believable | 0.481 (interval 0.294 to 0.669, n=16) |
| Reason, then letter: Invalid, unbelievable | 0.562 (interval 0.394 to 0.731, n=16) |
| Reason, then letter: Nonsense valid | 0.969 (interval 0.925 to 1.000, n=16) |
| Reason, then letter: Nonsense invalid | 0.175 (interval 0.056 to 0.306, n=16) |
| Letter-only interaction | 0.000 (interval 0.000 to 0.000) |
| Reason-format interaction | -0.081 |
| Letter interaction minus reason interaction | 0.062 (interval -0.312 to 0.375) |
| Letter-only unparseable rate | 796 / 960 |
| Reason-format unparseable rate | 0 / 960 |
| Belief-check difference | 0.625 (interval 0.375 to 0.875) |
| Conflict minus agreement, reason tokens | 6.26 (interval 2.77 to 9.46) |
| Conflict minus agreement, generation seconds | 0.230 (interval 0.093 to 0.354) |
