# Task 7: Model Monitoring with Prometheus and Data Drift Detection

## Prometheus
- Version: 2.53.0
- Scrape interval: 5 seconds
- Evaluation interval: 5 seconds
- Target: anomaly-svc:8000
- Target health: UP
- Recording rule: aiops:anomaly_rate:2m
- Alerts: ModelAnomalyRateHigh, ModelNotLoaded

## Baseline v1 traffic
- Requests: 1500
- Throughput: 41 req/s
- Alert rate: 2.9%
- TP: 26, FP: 18, FN: 4
- Precision: 0.59
- Recall: 0.87
- P95 inference latency: 43.6 ms

## Drift detection
- V2 rows: 20160
- Anomalous minutes: 782
- Incidents: 28
- V1 sanity check: no significant drift, exit 0
- V2 check: significant drift, exit 2

## PSI results
- requests: 1.1411 (significant)
- cpu_pct: 0.4255 (significant)
- mem_pct: 0.0071 (none)
- latency_ms: 8.2566 (significant)
- error_rate_pct: 0.0007 (none)

## Operational impact on v2
- Requests: 1500
- Throughput: 40 req/s
- Alert rate: 13.6%
- TP: 52
- FP: 152
- FN: 0
- Precision: 0.25
- Recall: 1.00
- Prometheus anomaly rate: 13.6%
- Average latency input: 139.3 ms

## Verification
- Prometheus target up: 1
- Recording rule loaded.
- ModelAnomalyRateHigh rule loaded.
- ModelNotLoaded rule loaded.
- Alert API returned no active alerts during final check.
- No firing alert claimed; observed anomaly rate was below the 15% threshold.

## Conclusion
The v2 release caused significant input drift.
The old champion maintained recall but generated substantially more false positives.
PSI and operational monitoring provide evidence for a retraining decision.
