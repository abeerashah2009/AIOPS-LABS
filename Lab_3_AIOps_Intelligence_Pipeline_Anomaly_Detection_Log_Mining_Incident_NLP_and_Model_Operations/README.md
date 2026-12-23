# AIOps Intelligence Pipeline: Anomaly Detection, Log Mining, Incident NLP and Model Operations

## Project Overview

This project implements an end-to-end AIOps intelligence pipeline for monitoring system metrics, detecting anomalies, mining application logs, classifying incident tickets, tracking experiments, and deploying machine-learning inference services.

The pipeline combines traditional machine learning, deep learning, log analysis, NLP, MLflow experiment tracking, and Docker-based API deployment.

## Environment

- OS: Ubuntu 24.04
- Python: 3.12.3
- PyTorch: 2.3.1+cpu
- Scikit-learn: 1.5.0
- Pandas: 2.2.2
- NumPy: 1.26.4
- MLflow: 2.14.1
- Drain3: 0.9.11
- FastAPI: 0.168.4
- Docker Engine: 29.9.0
- Docker Compose: 5.6.0

A dependency compatibility conflict exists between Drain3's cachetools 4.2.1 pin and MLflow's cachetools 5.x requirement. Runtime imports and Drain3 smoke tests were verified separately.

## Project Structure

```text
Lab_3_AIOps_Intelligence_Pipeline_Anomaly_Detection_Log_Mining_Incident_NLP_and_Model_Operations/
├── data/
├── src/
├── models/
├── reports/
├── mlflow/
├── serving/
│   ├── app/
│   ├── models/
│   ├── Dockerfile
│   └── requirements.txt
└── evidence/
```

## Task 1 — Generate and Inspect AIOps Datasets

Generated deterministic datasets using seed 42:

- Metrics dataset: 10,080 rows and 260 anomalies.
- Week 2 metrics: 2,880 rows and 75 anomalies.
- Application log: 40,801 lines.
- Incident tickets: 1,000 records across five categories.

All dataset assertions passed.

Evidence: `evidence/task-1-datasets.txt`

## Task 2 — Feature Engineering and Isolation Forest

Implemented rolling statistics, rolling standard deviations, z-scores, and time-based features.

- Feature matrix: 10,080 rows × 22 columns.
- Missing values: 0.
- Precision: 0.6739.
- Recall: 0.7750.
- F1 score: 0.7209.
- Events detected: 3/3.

Model: `models/iforest.joblib`

Evidence: `evidence/task-2-iforest.txt`

## Task 3 — Deep Learning Autoencoder

Implemented a PyTorch dense autoencoder for anomaly detection.

- Architecture: 50 → 32 → 8 → 32 → 50.
- Training epochs: 20.
- Loss decreased from 0.89651 to 0.12603.
- Precision: 0.6809.
- Recall: 0.8000.
- F1 score: 0.7356.
- Events detected: 3/3.

Model: `models/autoencoder.pt`

Evidence: `evidence/task-3-autoencoder.txt`

## Task 4 — Log Template Mining and Signal Fusion

Used Drain3 to extract templates from application logs and identify rare patterns.

- Log lines processed: 40,801.
- Templates discovered: 8.
- Rare clusters: 5, 6, 7, 8.
- Log-only recall: 0.7500.
- OR fusion recall: 0.9500.
- AND fusion precision: 1.0000.

Evidence: `evidence/task-4-logs.txt`

## Task 5 — Incident Ticket Classification

Implemented a TF-IDF and Logistic Regression classification pipeline with parameter search.

- Best C: 1.0.
- TF-IDF n-grams: (1, 2).
- Cross-validation macro F1: 0.9562.
- Test accuracy: 0.9600.
- Test macro F1: 0.9600.

Model: `models/ticket_clf.joblib`

Evidence: `evidence/task-5-tickets.txt`

## Task 6 — MLflow Experiment Tracking and Model Registry

Integrated MLflow for experiment tracking and model version management.

- Evaluated C values: 0.1, 1.0, 10.0.
- Registered the incident classifier.
- Selected version 2 as the `champion` alias.
- Champion macro F1: approximately 0.9600.
- Verified MLflow server health and model prediction.

Evidence: `evidence/task-6-mlflow.txt`

## Task 7 — Containerised Inference API

Built a FastAPI service with three endpoints:

- `GET /health`
- `POST /v1/classify`
- `POST /v1/anomaly`

Docker image: `aiops-api:1.0`

Security and validation:

- Runs as non-root user `appuser` (UID 10001).
- Binds to `0.0.0.0`.
- Includes a Docker health check.
- Rejects invalid or insufficient input with HTTP 422.

Classification and anomaly inference tests passed.

Evidence: `evidence/task-7-container-api.txt`

## Task 8 — Drift Detection, Retraining and Redeployment

Implemented Population Stability Index (PSI) and Kolmogorov–Smirnov drift analysis.

Significant drift was identified in:

- CPU
- Latency
- Request rate

The Isolation Forest model was retrained using week 2 data and registered in MLflow as the champion version of `metric-anomaly-detector`.

### Drift and alert-rate results

- Original model alert rate: 13.82%.
- Retrained model alert rate: 4.72%.
- Normal points corrected: 118.
- Target alert budget: 3%.

The retrained model reduced alerts, but the 4.72% rate remains above the 3% target. Its day-two recall was 0.618 compared with 1.000 for the original model. This trade-off is documented rather than presented as a complete performance improvement.

### Production redeployment

- New Docker image: `aiops-api:1.1`.
- Container health: healthy.
- Runtime user: `appuser`.
- The selected week-two payload changed from an anomaly under v1 to a normal result under v2.

Evidence: `evidence/task-8-drift-retraining.txt`

## Evidence

The `evidence/` directory contains environment setup and task-by-task verification records for all eight tasks.

## Technologies Used

Python, PyTorch, Scikit-learn, Pandas, NumPy, SciPy, Isolation Forest, Autoencoder, Drain3, TF-IDF, Logistic Regression, MLflow, FastAPI, Docker, and Linux.
