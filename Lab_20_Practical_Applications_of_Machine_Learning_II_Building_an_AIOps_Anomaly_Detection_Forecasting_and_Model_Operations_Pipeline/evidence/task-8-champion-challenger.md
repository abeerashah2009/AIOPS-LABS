# Task 8: Retraining, Champion/Challenger and Zero-Downtime Promotion

## Retraining
- Dataset: data/metrics_v2.csv
- Run tag: retrain-v2
- Registered challenger: v3
- Best candidate: iforest_n100_s1024

## Champion/Challenger Evaluation
| Metric | Champion v1 | Challenger v3 |
|---|---:|---:|
| F1 | 0.395 | 0.624 |
| Precision | 0.253 | 0.590 |
| Recall | 0.899 | 0.663 |
| False alerts/day | 108.0 | 22.5 |

- Decision: promoted
- Previous alias: v1
- Champion alias: v3

## Hot Reload
- Exported champion v3.
- Reload endpoint returned status reloaded.
- Health endpoint returned status ok.
- No container rebuild or restart required.

## Production Recovery
- Dataset: metrics_v2.csv
- Requests: 1500
- Throughput: 43 req/s
- Alert rate: 4.8%
- TP: 47
- FP: 25
- FN: 5
- Precision: 0.65
- Recall: 0.90
- Prometheus rolling anomaly rate: 5.23%
- Active model version: 3

## Rollback Readiness
- Previous alias exported successfully to /tmp/rollback-bundle.
- Rollback target: v1
- Champion alias: v3
- Previous alias: v1
- Production health version: 3
- Production rollback was not performed.

## Conclusion
The challenger improved F1 and reduced false alerts.
Version 3 was promoted and hot-reloaded successfully.
The previous champion remains available for rollback.
