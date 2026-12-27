# Task 2 — Feature Engineering and Statistical Baseline

## Implementation
- Shared feature module: `src/features.py`
- Evaluation utilities: `src/eval_utils.py`
- Robust z-score detector: `src/baseline.py`
- Rolling window: 60 minutes, using past values only.
- Chronological split: 7 days train, 3 days validation, 4 days test.

## Test Results

| Threshold | Precision | Recall | F1 | False Alerts/Day |
|---:|---:|---:|---:|---:|
| 3.0 | 0.2515 | 0.7410 | 0.3756 | 82.75 |
| 3.5 | 0.4192 | 0.7349 | 0.5339 | 41.00 |
| 4.0 | 0.6103 | 0.7169 | 0.6593 | 18.75 |
| 5.0 | 0.8613 | 0.7108 | 0.7789 | 4.75 |
| 6.0 | 0.9580 | 0.6867 | 0.8000 | 1.25 |

## Incident Analysis
All 8 test incidents were detected at threshold 4.0. The top deviating metric matched the incident type in all 8 cases.

## Interpretation
Increasing the threshold improves precision and reduces false alert bursts, but slightly reduces recall. The baseline demonstrates the alert-fatigue trade-off and provides useful root-cause hints.

## Verification
- Python compilation: PASS
- Baseline execution: PASS
- False alerts decrease monotonically: PASS
- Feature matrix: verify shape and missing values.
