
# Lab 7 — Deep Learning II: Sequence Models, Autoencoders, and Attention for AIOps Anomaly Detection

## Overview

This project implements an end-to-end AIOps anomaly detection pipeline using synthetic system telemetry and application logs.

It combines recurrent neural networks, autoencoders, sequence prediction, Transformer classification, ONNX model export, and containerized API serving.

## Objectives

- Generate synthetic telemetry containing injected incidents.
- Parse application logs into structured event sequences.
- Prepare chronological, leakage-safe time-series datasets.
- Compare LSTM and GRU forecasting models.
- Detect telemetry anomalies using an LSTM autoencoder.
- Detect abnormal log sequences using a DeepLog-style LSTM.
- Classify log sessions using a Transformer encoder.
- Export a trained model to ONNX and serve it through FastAPI and Docker.

## Technology Stack

- Python 3.12
- PyTorch
- NumPy and pandas
- scikit-learn
- ONNX and ONNX Runtime
- FastAPI
- Docker
- Ubuntu 24.04

## Project Structure

```text
Lab_7_Deep_Learning_II_Sequence_Models_Autoencoders_and_Attention_for_AIOps_Anomaly_Detection/
├── data/
│   ├── metrics.csv
│   ├── app.log
│   └── events.csv
├── models/
│   ├── lstm_forecaster.pt
│   ├── gru_forecaster.pt
│   ├── lstm_ae.pt
│   ├── lstm_ae.onnx
│   ├── deeplog.pt
│   ├── log_transformer.pt
│   ├── scaler.json
│   └── ae_config.json
├── reports/
├── serve/
│   ├── app.py
│   ├── Dockerfile
│   ├── lstm_ae.onnx
│   ├── ae_config.json
│   └── scaler.json
├── evidence/
├── .venv/
├── common.py
├── gen_data.py
├── parse_logs.py
├── check_windows.py
├── train_forecast.py
├── train_lstm_ae.py
├── deeplog.py
├── transformer_cls.py
├── export_onnx.py
├── make_payloads.py
├── validate.py
└── LAB7_ANNOTATED_NOTES.md
```

The `.venv/` directory is a local development environment and should not be committed.

## Task Implementation and Results

### Task 1 — Synthetic Telemetry and Log Parsing

Generated 20,160 one-minute telemetry observations with four features and six injected incidents.

Generated 3,000 application log sessions containing 240 anomalous sessions. The parser processed 35,691 lines with zero unmatched lines and identified 12 event templates.

Evidence: `evidence/task-1-telemetry-and-logs.txt`

### Task 2 — Leakage-Safe Windowing and Scaling

Created chronological training, validation, and test splits.

| Split | Rows |
|---|---:|
| Training | 14,112 |
| Validation | 2,016 |
| Test | 4,032 |

Used 60-step input windows, four telemetry features, and a five-step forecasting horizon. The scaler was fitted only on training data to prevent data leakage.

Evidence: `evidence/task-2-windowing-and-scaling.txt`

### Task 3 — LSTM and GRU Forecasting

Trained LSTM and GRU models to forecast latency and compared them with a persistence baseline.

| Model | Parameters | Test MAE |
|---|---:|---:|
| Persistence | 0 | 5.4107 ms |
| LSTM | 51,525 | 3.8483 ms |
| GRU | 38,725 | 3.8308 ms |

Both recurrent models outperformed the persistence baseline. The GRU achieved slightly lower error with fewer parameters.

Evidence: `evidence/task-3-recurrent-forecasters.txt`

### Task 4 — LSTM Autoencoder

Trained an LSTM autoencoder to learn normal telemetry patterns and identify anomalies through reconstruction error.

Selected configuration:
- Window length: 60
- Scoring region: last 5 time steps
- Threshold: approximately 0.17842

Evaluation:
- Precision: 0.589
- Recall: 0.895
- F1: 0.710
- Incidents detected: 6/6

Evidence: `evidence/task-4-lstm-autoencoder.txt`

### Task 5 — DeepLog-Style Log Anomaly Detection

Implemented next-event prediction using event embeddings and a two-layer LSTM.

Evaluation at `k=5`:
- Precision: 1.0
- Recall: 1.0
- F1: 1.0
- False-positive rate: 0.0

Evidence: `evidence/task-5-deeplog.txt`

### Task 6 — Transformer Session Classification

Implemented a Transformer encoder with token embeddings, positional embeddings, attention heads, and padding masks.

Evaluation:
- Precision: 1.0
- Recall: 1.0
- F1: 1.0
- Padding-mask invariance difference: 0.0

Evidence: `evidence/task-6-transformer.txt`

### Task 7 — ONNX Export and Containerized Serving

Exported the LSTM autoencoder to ONNX and verified inference parity against PyTorch.

| Check | Result |
|---|---:|
| Reconstruction max absolute difference | 5.96e-07 |
| Score max absolute difference | 1.91e-06 |
| ONNX batch inference (512 windows) | 90.3 ms |

Implemented a FastAPI service in `serve/app.py`.

API endpoints:

- `GET /health` — checks service and model status.
- `POST /score` — accepts a telemetry window containing 60 rows and four features.

Built Docker image `dl2/ae-scorer:1.0` using `python:3.12-slim`. The runtime uses ONNX Runtime rather than PyTorch and runs as non-root UID 10001.

API test results:
- Normal telemetry window: anomaly false.
- Latency spike: anomaly true.
- Error burst: anomaly true.
- Invalid 59-row request: HTTP 422.

Performance over 100 requests:
- p50: 7.5 ms
- p95: 8.4 ms
- Maximum: 14.1 ms
- Memory: 51.01 MiB / 512 MiB

The test container was removed after verification.

Evidence: `evidence/task-7-onnx-container-serving.txt`

## Running the Project

Activate the Python environment:

```bash
source .venv/bin/activate
```

Install project dependencies if required:

```bash
pip install numpy pandas scikit-learn torch onnx onnxruntime fastapi uvicorn
```

The project scripts are organized by task. Run the relevant generation, parsing, preprocessing, training, export, and validation scripts from the project directory.

For example, run the final validation:

```bash
python validate.py
```

The completed validation reported **10/10 checks passed**.

## Running the API Container

Build the serving image:

```bash
sudo docker build -t dl2/ae-scorer:1.0 serve/
```

Run the container:

```bash
sudo docker run -d \
  --name ae-scorer \
  -p 8080:8080 \
  --memory=512m \
  --restart unless-stopped \
  dl2/ae-scorer:1.0
```

Check service health:

```bash
curl http://localhost:8080/health
```

Remove the test container when finished:

```bash
sudo docker rm -f ae-scorer
```

## Final Verification

The completed pipeline passed all 10 final validation checks, covering:

1. Telemetry and log generation.
2. Windowing and scaling.
3. Recurrent forecasting.
4. Autoencoder anomaly detection.
5. DeepLog evaluation.
6. Transformer evaluation and padding-mask invariance.
7. ONNX export and parity.
8. Container health.
9. API anomaly decisions.
10. Invalid API input handling.

## Technical Takeaways

- Chronological splitting and training-only scaling help prevent data leakage.
- LSTM and GRU models can improve time-series forecasting.
- Reconstruction error provides a practical telemetry anomaly score.
- Next-event prediction can identify abnormal log sequences.
- Transformer attention masks are important for variable-length sessions.
- ONNX supports lightweight inference without the full PyTorch runtime.
- FastAPI and Docker provide a practical model-serving workflow.
- Non-root execution and memory limits improve container isolation.

## Evidence and Documentation

Task evidence is stored in the `evidence/` directory.

Detailed implementation explanations, experiment notes, evaluation results, and technical observations are available in:

`LAB7_ANNOTATED_NOTES.md`

---

**Project status:** All seven tasks completed. Final validation: **10/10 checks passed**.
