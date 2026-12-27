# Task 4: Log Anomaly Detection with Drain3

## Objective
Detect anomalies in application logs using Drain3 template mining and Isolation Forest.

## Implementation
- Created `src/log_anomaly.py`
- Implemented `build_count_matrix()`
- Applied numeric masking using Drain3.
- Converted log events into 5-minute count windows.
- Trained Isolation Forest on Day 1.
- Evaluated on Days 2 and 3.

## Execution Results
- Parsed log lines: 66,584
- Drain3 templates: 8
- Anomaly threshold: 0.6228

## Training Metrics (Day 1)
- Precision: 1.0000
- Recall: 1.0000
- F1 Score: 1.0000
- Event Recall: 1.0000

## Testing Metrics (Days 2-3)
- Precision: 1.0000
- Recall: 0.9118
- F1 Score: 0.9538
- Event Recall: 1.0000
- False Alerts Per Day: 0.0

## Most Anomalous Window
`2024-03-02 08:45:00 UTC`

Top anomalous templates:
1. Payment service timeout
2. Database connection refused
3. Retry burst

## Verification
- Templates: 8
- `test_f1`: 0.9538
- `test_event_recall`: 1.0
- `templates.csv` lines: 9

## Status
SUCCESS - Task 4 completed and verified.
