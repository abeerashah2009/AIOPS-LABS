
# Deep Learning Open Source Perspective: PyTorch, MLflow and ONNX Anomaly Detector

## Project Overview

This project builds an end-to-end time-series anomaly detection pipeline using open-source tools. It covers synthetic telemetry generation, PyTorch autoencoder training, MLflow experiment tracking, ONNX export, model evaluation, containerised inference, Prometheus metrics, serving parity and production fault drills.

The final inference service uses ONNX Runtime and FastAPI. PyTorch is not installed in the inference container.

## Technology Stack

- Python 3.12
- PyTorch 2.3.1 CPU
- NumPy 1.26.4
- Pandas 2.2.2
- Scikit-learn 1.5.1
- ONNX 1.16.1
- ONNX Runtime 1.18.1
- MLflow 2.14.3
- FastAPI 0.111.1
- Prometheus Client 0.20.0
- Docker

## Project Structure

```text
Lab_8_Deep_Learning_Open_Source_Perspective_PyTorch_MLflow_ONNX_Anomaly_Detector/
├── data/
│   ├── telemetry.csv
│   ├── windows.npz
│   ├── scaler.json
│   └── scaler_skewed.json
├── models/
│   ├── run-a/
│   └── run-b/
├── samples/
├── service/
│   ├── model/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── src/
│   ├── generate_data.py
│   ├── features.py
│   ├── model.py
│   ├── train.py
│   ├── evaluate.py
│   ├── export_onnx.py
│   ├── promote.sh
│   ├── resolve_champion.py
│   ├── make_samples.py
│   └── replay.py
├── evidence/
├── reports/
├── requirements.txt
├── requirements.lock
└── README.md
```

## Dataset and Feature Engineering

- Generated 14 days of minute-level synthetic telemetry.
- Total observations: 20,160.
- Four input features:
  - `cpu_pct`
  - `mem_pct`
  - `latency_ms`
  - `error_rate_pct`
- Injected incident types:
  - CPU spikes
  - Error bursts
  - Latency degradation
  - Memory leaks
- Total anomalous minutes: 1,350.
- Used chronological train, validation and test splits.
- Fitted the scaler using training data only.
- Window size: 32 time steps.
- Test windows: 10,049.
- Anomalous test windows: 1,722.

## Model Training and Evaluation

A PyTorch window autoencoder was trained to reconstruct normal telemetry windows.

The selected champion was Run A:

- Architecture: Dense autoencoder
- Hidden dimension: 64
- Bottleneck: 16
- Parameters: 18,704
- Training epochs: 25
- Validation loss: approximately 0.167536

The anomaly threshold was calibrated using the 99.5th percentile of validation reconstruction errors.

### Test Results

| Metric | Result |
|---|---:|
| Threshold | 0.271461 |
| True positives | 1,625 |
| False positives | 28 |
| False negatives | 97 |
| True negatives | 8,299 |
| Precision | 0.983 |
| Recall | 0.944 |
| F1 score | 0.963 |
| False positive rate | 0.0034 |

Memory leak detection had the lowest per-incident recall and was identified as an area for improvement.

## MLflow Tracking and Model Registry

MLflow was used to track experiments, parameters, metrics and model artefacts.

Two candidate runs were evaluated:

| Candidate | Bottleneck | Validation loss | F1 |
|---|---:|---:|---:|
| Run A | 16 | 0.167536 | 0.963 |
| Run B | 4 | 0.194860 | 0.957 |

The registered model is `aiops-window-ae`.

- Registered versions: 2
- Champion alias: version 1
- Champion run: `ec8fcf82cce6448ea282d8f6a405b555`

The champion was selected based on its higher F1 score.

## ONNX Export

The selected model was exported to ONNX using opset 17.

- ONNX graph validation passed.
- Dynamic batch dimensions were verified.
- Tested batch sizes: 1, 7 and 300.
- Invalid input dimensions were rejected.
- Maximum observed PyTorch/ONNX parity difference: 0.
- ONNX Runtime CPU inference was benchmarked against PyTorch.

## Containerised Inference Service

The FastAPI service uses ONNX Runtime for framework-neutral inference.

Docker image: `aiops-ae:1.0`

Security configuration:

- Python 3.12.3 slim base image.
- Non-root runtime UID: 10001.
- CPU limit: 1.
- Memory limit: 512 MB.
- Read-only root filesystem.
- Temporary filesystem mounted at `/tmp`.
- ONNX Runtime threads: 1.
- Host binding: `127.0.0.1:8000`.
- Restart policy: `unless-stopped`.
- PyTorch is not installed in the inference image.

### API Endpoints

| Endpoint | Purpose |
|---|---|
| `GET /health` | Service and model health |
| `POST /score` | Score one telemetry window |
| `POST /score_batch` | Score multiple windows |
| `GET /metrics` | Prometheus metrics |

Input windows contain 32 rows with four raw telemetry features.

### Sample Inference Results

| Sample | Score | Prediction | Top feature |
|---|---:|---|---|
| Normal | 0.143817 | Normal | latency_ms |
| CPU spike | 1.506148 | Anomaly | cpu_pct |
| Latency degradation | 30.604694 | Anomaly | latency_ms |

Invalid 31-row input returned HTTP 422.

## Serving Parity and Load Testing

The complete test week was replayed through the production API and compared with offline model scores.

| Metric | Result |
|---|---:|
| Windows replayed | 10,049 |
| Maximum score difference | 0.0003662 |
| Flag agreement | 100% |
| Service F1 | 0.963 |
| Replay result | PASS |

Load testing used ApacheBench with 2,000 requests and 8 concurrent clients.

| Metric | Result |
|---|---:|
| Completed requests | 2,000 |
| Failed requests | 0 |
| Throughput | 464.09 requests/sec |
| 95th percentile | 38 ms |
| 99th percentile | 56 ms |
| Mean ONNX inference | 0.478 ms |
| Container memory | 60.98 MiB |

## Production Fault Drills

### Fault Drill 1: Incorrect Model Path

A container was launched with `MODEL_DIR=/app/missing`.

- Container exited with status 1.
- ONNX Runtime reported `NO_SUCHFILE`.
- Root cause: the configured model directory did not contain `ae.onnx`.
- Fix: configure the correct model directory.
- Broken container was removed.

### Fault Drill 2: Training/Serving Skew

A second scaler was generated using all 14 days of telemetry, including incident data.

The skewed service reported healthy but failed parity:

- Maximum score difference: 953.2
- Flag agreement: 98.965%
- F1: 0.947

The production service retained 100% flag agreement and F1 0.963 after the skewed container was removed.

**Lesson:** The scaler is part of the model artefact. It must be versioned and deployed together with the ONNX model and threshold. A healthy endpoint alone does not prove prediction correctness.

## Reproducibility

Activate the project environment:

```bash
source .venv/bin/activate
```

Start the MLflow tracking server from the project directory:

```bash
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000

mlflow server \
  --backend-store-uri "sqlite:///$PWD/mlflow.db" \
  --default-artifact-root "$HOME/dl-aiops/mlruns" \
  --host 127.0.0.1 \
  --port 5000 \
  --workers 1
```

Build the inference image:

```bash
sudo docker build -t aiops-ae:1.0 service/
```

Run the hardened inference container:

```bash
sudo docker run -d --name aiops-ae \
  -p 127.0.0.1:8000:8000 \
  --cpus 1 \
  --memory 512m \
  --read-only \
  --tmpfs /tmp \
  -e ORT_THREADS=1 \
  --restart unless-stopped \
  aiops-ae:1.0
```

Run the full validation checklist:

```bash
~/dl-aiops/validate.sh
```

Expected final validation result:

```text
passed=18 failed=0
```

## Evidence

Task evidence is stored in the `evidence/` directory:

- Task 1: CPU stack audit and dependency verification.
- Task 2: Synthetic telemetry and windowing.
- Task 3: PyTorch training and MLflow tracking.
- Task 4: Threshold calibration and evaluation.
- Task 5: ONNX export, parity and registration.
- Task 6: MLflow server, REST API and champion registry.
- Task 7: Containerised inference service.
- Task 8: Serving parity, load testing and fault drills.

## Conclusion

This project demonstrates an end-to-end open-source anomaly detection workflow, from telemetry generation and PyTorch training to ONNX deployment and production validation.

The work demonstrates reproducible training, model registry management, framework-neutral inference, container security, monitoring, load testing and detection of training/serving skew.
