# Task 1 — Generate and Explore Labelled Operational Telemetry

## Objective
Generate reproducible ShopFast operational metrics and application logs with labelled incidents.

## Dataset Generation
- Generator: `src/gen_data.py`
- Random seed: 42
- Metrics period: 14 days, per-minute frequency
- Metrics rows: 20,160
- Anomalous minutes: 677 (3.4%)
- Labelled incidents: 28
- Application log lines: 66,584
- Log incident periods: 12

## Incident Distribution
| Incident Type | Count |
|---|---:|
| cpu_spike | 6 |
| latency_spike | 6 |
| error_burst | 6 |
| memory_leak | 5 |
| traffic_drop | 5 |

## Normal vs Anomalous Median Metrics

| Metric | Normal | Anomalous |
|---|---:|---:|
| Requests | 509.8 | 428.7 |
| CPU (%) | 50.7 | 48.8 |
| Memory (%) | 45.0 | 58.6 |
| Latency (ms) | 111.4 | 114.0 |
| Error rate (%) | 0.6 | 0.7 |

## Traffic Seasonality
- Minimum hourly average: 302 requests at hour 23.
- Maximum hourly average: 740 requests at hour 11.

## Observation
Anomalous periods do not always produce high median values across all metrics. Traffic drops and metric-specific incidents can overlap with normal operating ranges. Static thresholds alone are insufficient; context-aware anomaly detection is required.

## Verification
- Python compilation: PASS
- Metrics CSV generation: PASS
- Incident JSON validation: PASS
- Application log generation: PASS
- Incident distribution: PASS
- Normal/anomalous comparison: PASS

## Generated Files
- `src/gen_data.py`
- `data/metrics.csv`
- `data/incidents.json`
- `data/app.log`
- `data/log_incidents.json`
