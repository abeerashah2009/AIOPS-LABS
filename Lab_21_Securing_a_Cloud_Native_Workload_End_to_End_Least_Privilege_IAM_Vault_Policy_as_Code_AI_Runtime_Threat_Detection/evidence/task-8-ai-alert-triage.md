# Task 8: AI-Assisted Alert Triage

## Dataset
- Synthetic events: 4,280
- Attack events: 50
- Aggregation: 5-minute pod windows

## Isolation Forest
- Estimators: 300
- Contamination: 0.005
- Random state: 42
- Attack windows: 4
- Flagged windows: 10
- Recall: 1.000 (100%)
- Precision: 0.400 (40%)

## Live Falco Scoring
- Live flagged windows: 1
- Flagged workload: shop-api
- Secret reads: 3
- Shell events: 1
- Unique rules: 2
- Unique processes: 2

## Interpretation
1. The model combines multiple weak signals. The combination of event counts, rule diversity, process diversity, priority, shell activity and secret access helps rank unusual windows.
2. High recall is useful for security triage because missing an intrusion is costly. The 40% precision means analysts must investigate false positives.
3. The live event was flagged despite night=0. Secret access, shell activity, event volume and process/rule diversity contributed to its anomaly score.
4. An attacker may evade individual detections by changing processes or reducing suspicious activity. Compensating controls include least-privilege IAM, Vault access restrictions, policy-as-code, Falco runtime monitoring and human review of anomaly alerts.

## Evidence
- ml/events_week.csv
- ml/triage.py
- results/triage_report.csv
- results/live_scored.csv
- evidence/falco-live.jsonl

Status: AI-assisted triage and live alert scoring verified.
