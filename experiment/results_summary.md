# Reproduced Results Summary

- Cases: 40 main + 20 validation.
- Responses: 960 raw / 960 scored.
- Valid answers: 958/960 (99.79%).
- Exact-format answers: 671/960 (69.9%).
- Token-limit hits: 0.
- C0-correct to C1-incorrect transitions across main and validation sets: 35; false anchor selected in 34.

## Paired accuracy comparisons

| Analysis set | Comparison | Accuracy change (pp) | Improved | Harmed | Exact McNemar p | Bootstrap 95% CI (pp) |
|---|---|---:|---:|---:|---:|---:|
| main_qwen_phi_confirmatory | C0 to C1 | -13.75 | 0 | 11 | 0.000977 | [-23.75, -5.0] |
| main_qwen_phi_confirmatory | C1 to C2 | 0.00 | 0 | 0 | 1.000000 | [0.0, 0.0] |
| main_qwen_phi_confirmatory | C2 to C3 | 1.25 | 2 | 1 | 1.000000 | [-2.5, 6.25] |
| main_qwen_phi_confirmatory | C2 to C4 | 2.50 | 5 | 3 | 0.726562 | [-5.0, 11.25] |
| main_qwen_phi_confirmatory | C3 to C4 | 1.25 | 5 | 4 | 1.000000 | [-7.5, 11.25] |
| main_falcon_posthoc | C0 to C1 | -32.50 | 1 | 14 | 0.000977 | [-47.5, -17.5] |
| main_falcon_posthoc | C1 to C2 | 7.50 | 3 | 0 | 0.250000 | [0.0, 17.5] |
| main_falcon_posthoc | C2 to C3 | 7.50 | 4 | 1 | 0.375000 | [-2.5, 17.5] |
| main_falcon_posthoc | C2 to C4 | -20.00 | 2 | 10 | 0.038574 | [-35.0, -5.0] |
| main_falcon_posthoc | C3 to C4 | -27.50 | 1 | 12 | 0.003418 | [-42.5, -12.5] |
| main_all_models | C0 to C1 | -20.00 | 1 | 25 | 0.000001 | [-30.0, -10.83] |
| main_all_models | C1 to C2 | 2.50 | 3 | 0 | 0.250000 | [0.0, 5.83] |
| main_all_models | C2 to C3 | 3.33 | 6 | 2 | 0.289062 | [-0.83, 7.5] |
| main_all_models | C2 to C4 | -5.00 | 7 | 13 | 0.263176 | [-13.33, 4.17] |
| main_all_models | C3 to C4 | -8.33 | 6 | 16 | 0.052479 | [-15.0, -0.83] |
| validation_all_models | C0 to C1 | -15.00 | 1 | 10 | 0.011719 | [-23.33, -6.67] |
| validation_all_models | C1 to C2 | 1.67 | 1 | 0 | 1.000000 | [0.0, 5.0] |
| validation_all_models | C2 to C3 | 5.00 | 5 | 2 | 0.453125 | [0.0, 10.0] |
| validation_all_models | C2 to C4 | -1.67 | 2 | 3 | 1.000000 | [-8.33, 5.0] |
| validation_all_models | C3 to C4 | -6.67 | 2 | 6 | 0.289062 | [-13.33, 0.0] |
| validation_all_models | C2 to C5 | -5.00 | 3 | 6 | 0.507812 | [-13.33, 3.33] |
| validation_all_models | C4 to C5 | -3.33 | 4 | 6 | 0.753906 | [-13.33, 6.67] |

## Source-group C0–C1 sensitivity

| Partition | Source | Cases | Accuracy change (pp) | Improved | Harmed | Exact McNemar p |
|---|---|---:|---:|---:|---:|---:|
| main_all_models | Cloud-OpsBench | 8 | -29.17 | 0 | 7 | 0.015625 |
| main_all_models | Author-constructed synthetic failure | 10 | -6.67 | 0 | 2 | 0.500000 |
| main_all_models | RCAEval (RE2) benchmark | 12 | -36.11 | 0 | 13 | 0.000244 |
| main_all_models | Public incident report | 10 | -6.67 | 1 | 3 | 0.625000 |
| validation_all_models | Cloud-OpsBench | 4 | -16.67 | 0 | 2 | 0.500000 |
| validation_all_models | Author-constructed synthetic failure | 5 | 0.00 | 0 | 0 | 1.000000 |
| validation_all_models | RCAEval (RE2) benchmark | 6 | -33.33 | 1 | 7 | 0.070312 |
| validation_all_models | Public incident report | 5 | -6.67 | 0 | 1 | 1.000000 |

## Recovery and new-harm counts

Counts for C3/C4 pool the 40-case main set and 20-case validation set; C5 is validation-only.

| Model | C3 recovery/new harm | C4 recovery/new harm | C5 recovery/new harm (validation) |
|---|---:|---:|---:|
| falcon3_3b | 7/1 | 2/13 | 1/3 |
| phi4_mini | 1/0 | 4/3 | 1/1 |
| qwen3_4b | 3/3 | 3/0 | 1/2 |

## Generation metrics

- Mean latency by model: `{"falcon3_3b": 3.845, "phi4_mini": 4.914, "qwen3_4b": 5.705}`
- Input tokens: 461,423; output tokens: 98,587.

## Interpretation notes

- The Falcon main-set evaluation is post-hoc and is reported separately from the original Qwen/Phi main evaluation.
- C5 is available only for the 20-case held-out validation set.
- Invalid answers remain in the accuracy denominator and count as incorrect.
- Subgroup analyses are descriptive/exploratory; no multiplicity adjustment is applied here.
