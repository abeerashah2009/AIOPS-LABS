# Machine Learning Model Development and Deployment II

## Overview
End-to-end Incident Prediction system using Python, MLflow, FastAPI, Docker and Kubernetes.

## Tasks Completed
1. Reproducible telemetry datasets and validation.
2. MLflow experiments and hyperparameter tuning.
3. Model registry, aliases and model export.
4. FastAPI prediction service and Prometheus metrics.
5. Hardened Docker image with non-root user.
6. Kubernetes deployment, health probes and failure drills.
7. Traffic replay, drift detection and model evaluation.
8. Combined-data retraining, promotion gate, deployment and rollback.

## Model Promotion Results
- Best run: v1+v2-hist_gb-5
- Validation PR-AUC: 0.6394
- Registered model version: 2
- Champion alias: version 2
- Previous alias: version 1
- v2 PR-AUC gain: +0.1245
- v1 PR-AUC regression: +0.0271
- Promotion gate: PASS

## Kubernetes Deployment
- Namespace: aiops-ml
- Deployment: incident-api
- Docker image: incident-api:1.1.0
- Model version: 2
- Data version: v1+v2
- Replicas: 2
- Container UID: 10001
- Serving tests: 9 passed

## Rollback Test
Successfully rolled back to model version 1, verified readiness, and rolled forward to model version 2.

## Traffic Replay
- Rows: 2000
- Requests: 20
- Errors: 0
- Predicted incident rate: 0.504
- Actual incident rate: 0.354

## Useful Commands
```bash
source .venv/bin/activate
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
python ml/validate_data.py data/telemetry_v1.csv data/telemetry_v2.csv
python ml/evaluate.py --alias champion
python ml/promote.py
cd serving && python -m pytest -q
kubectl -n aiops-ml get pods
```

## Evidence
See the evidence directory for environment setup, dataset validation, MLflow experiments, drift monitoring and model promotion/rollout records.

## Security
Do not commit virtual environments, credentials, tokens, private keys, caches, temporary files or local MLflow databases.
