# Task 3 — ML Anomaly Detection and MLflow Registry

## Tracking
- MLflow: 2.14.3
- Backend: SQLite
- Experiment: infra-anomaly
- Experiment ID: 1
- Tracking server: 127.0.0.1:5000

## Candidates
- Isolation Forest: 4 configurations
- Local Outlier Factor: k=20 and k=50
- Total trained models: 6

## Best Candidate
- Model: iforest_n200_s1024
- Validation F1: 0.6065
- Test F1: 0.636
- Test event recall: 1.00
- Test false alerts/day: 16.5

## Model Registry
- Registered model: infra-anomaly-detector
- Version: 1
- Alias: champion
- Threshold: 0.48660323071140504
- Model artifacts: 6

## Baseline Comparison
- Statistical baseline test F1: 0.8000
- Best ML test F1: 0.636
- ML has not outperformed the baseline on this dataset.

## Verification
- MLflow health: PASS
- Six candidate runs: PASS
- Model artifacts: PASS
- Champion alias: PASS
- Registry tags: PASS
