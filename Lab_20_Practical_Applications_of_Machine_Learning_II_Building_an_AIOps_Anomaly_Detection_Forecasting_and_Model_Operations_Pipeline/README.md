# AIOps Anomaly Detection, Forecasting & Model Operations Pipeline

## Project Overview
This project builds an end-to-end AIOps pipeline for telemetry monitoring, anomaly detection, log anomaly analysis, traffic forecasting, model registry management, containerized model serving, and production model promotion.

## Technology Stack
- Python 3
- Pandas, NumPy, Scikit-learn
- MLflow Model Registry
- FastAPI
- Docker
- Prometheus
- Isolation Forest and Local Outlier Factor
- Linux and Bash

## Project Tasks

| Task | Description |
|---|---|
| 1 | Telemetry data preparation |
| 2 | Baseline anomaly detection |
| 3 | MLflow experiment tracking and model registry |
| 4 | Log anomaly detection |
| 5 | Traffic forecasting |
| 6 | Champion model containerization and API serving |
| 7 | Prometheus monitoring and data drift detection |
| 8 | Champion/challenger evaluation, model promotion, hot reload and rollback readiness |

## Task 8: Model Promotion Results

The challenger model (v3) was evaluated against the existing champion (v1).

| Metric | Champion v1 | Challenger v3 |
|---|---:|---:|
| F1 | 0.395 | 0.624 |
| Precision | 0.253 | 0.590 |
| Recall | 0.899 | 0.663 |
| False alerts/day | 108.0 | 22.5 |

**Decision:** Challenger v3 promoted to champion.

- Active champion: v3 (`iforest_n100_s1024`)
- Previous champion: v1 (`iforest_n200_s1024`)
- Hot reload: successful
- Production health: healthy
- Rollback bundle: exported and verified

## Production Replay Results

- Requests replayed: 1500
- Throughput: 43 requests/second
- Alert rate: 4.8%
- Precision: 0.65
- Recall: 0.90
- Prometheus rolling anomaly rate: approximately 5.23%

## Project Structure

```text
.
├── data/
├── evidence/
├── manifests/
├── mlflow/
├── monitoring/
├── results/
├── service/
├── src/
├── requirements-lab.txt
├── .gitignore
└── README.md
```

## Evidence

Task-by-task execution evidence is stored in the `evidence/` directory.

## Run

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Run the model training script:

```bash
python src/train_detectors.py --data data/metrics_v2.csv --run-tag retrain-v2
```

Export the current champion:

```bash
python src/export_model.py
```

Check the serving API:

```bash
curl http://127.0.0.1:8000/health
```

## Conclusion

The project demonstrates an end-to-end AIOps workflow, from telemetry preparation and machine-learning experiments to production deployment, monitoring, drift analysis, and controlled model promotion with rollback readiness.
