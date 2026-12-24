# Lab 7 — Annotated Technical Notes
## Deep Learning II: Sequence Models, Autoencoders, and Attention for AIOps Anomaly Detection

## 1. Project Overview

This project builds an end-to-end AIOps anomaly detection pipeline using synthetic system telemetry and application logs.

The workflow covers:

1. Generating telemetry and application log data.
2. Parsing logs into event sequences.
3. Creating chronological, leakage-safe time-series datasets.
4. Training LSTM and GRU forecasting models.
5. Training an LSTM autoencoder for telemetry anomaly detection.
6. Training a DeepLog-style LSTM for log anomaly detection.
7. Training a Transformer encoder for session classification.
8. Exporting the autoencoder to ONNX.
9. Serving the ONNX model through a containerized FastAPI application.

The implementation uses Python, PyTorch, pandas, NumPy, ONNX, ONNX Runtime, FastAPI, and Docker.

---

## 2. Environment and Project Structure

- Operating system: Ubuntu 24.04.5 LTS
- Python: 3.12.3
- Environment: Python virtual environment (`.venv`)
- Deep learning framework: PyTorch
- Model interchange format: ONNX
- Runtime inference: ONNX Runtime
- API framework: FastAPI
- Container runtime: Docker

Important project directories:

- `data/` — generated telemetry, raw logs, and parsed event sequences.
- `models/` — trained model checkpoints and model configuration.
- `reports/` — evaluation metrics and experiment results.
- `serve/` — ONNX model, API application, and Dockerfile.
- `evidence/` — task-by-task verification records.

The Python virtual environment and temporary runtime files are local development artifacts and should not be committed.

---

## 3. Task 1 — Synthetic Telemetry and Log Parsing

### Objective

Generate realistic telemetry and application logs containing normal behavior and injected anomalies. Parse raw log lines into structured event sequences.

### Telemetry

The generated metrics dataset contains:

- 20,160 one-minute observations.
- Four features:
  - `cpu_pct`
  - `mem_pct`
  - `latency_ms`
  - `error_rate`
- 200 anomalous points.
- Six injected telemetry incidents.

### Application logs

The generated application log dataset contains:

- 3,000 sessions.
- 240 anomalous sessions.
- 35,691 raw log lines.
- 35,691 successfully parsed lines.
- Zero unmatched lines.

The parser identified 12 event templates.

The parsed event dataset contains 3,000 sessions and 240 anomalous sessions.

Anomaly categories:

- `auth_failure`
- `checksum`
- `disk_error`
- `out_of_order`
- `timeout`

There are 2,760 normal sessions and 48 sessions in each anomaly category.

### Verification

The parser successfully processed every generated log line. The event sequences were verified as identical during the consistency check.

Evidence: `evidence/task-1-telemetry-and-logs.txt`

---

## 4. Task 2 — Leakage-Safe Windowing and Scaling

### Objective

Prepare time-series windows for forecasting and autoencoder training while preventing test-data leakage.

### Chronological split

The metrics data was split chronologically:

| Split | Rows |
|---|---:|
| Training | 14,112 |
| Validation | 2,016 |
| Test | 4,032 |
| Total | 20,160 |

All 200 anomalous points are in the test split. Training and validation contain no injected anomalous points.

### Window configuration

- Input window: 60 time steps.
- Number of features: 4.
- Forecast horizon: 5 time steps.
- Data type: `float32`.

Forecast window shapes:

- Training: `(14048, 60, 4)`
- Validation: `(1952, 60, 4)`
- Test: `(3968, 60, 4)`

Autoencoder window shapes:

- Training: `(14053, 60, 4)`
- Validation: `(1957, 60, 4)`
- Test: `(3973, 60, 4)`

### Leakage prevention

The scaler was fitted using training data only and then applied to validation and test data.

Training-only scaler mean:

`[41.078, 60.078, 121.23, 1.032]`

The all-data mean was different:

`[40.145, 60.048, 120.316, 1.004]`

Fitting the scaler on all data would expose the training process to test-set statistics. Therefore, the training-only scaler was retained.

Window and target alignment checks passed.

Evidence: `evidence/task-2-windowing-and-scaling.txt`

---

## 5. Task 3 — LSTM and GRU Forecasting

### Objective

Train recurrent models to forecast the next five latency values and compare their performance with a persistence baseline.

### Model architectures

Two recurrent forecasting models were trained:

- LSTM forecaster: 51,525 parameters.
- GRU forecaster: 38,725 parameters.

The persistence baseline predicts future latency using the most recent observed latency.

### Test results

| Model | Test MAE |
|---|---:|
| Persistence | 5.4107 ms |
| LSTM | 3.8483 ms |
| GRU | 3.8308 ms |

Both recurrent models improved on the persistence baseline.

The GRU achieved slightly lower MAE with fewer parameters.

### Why GRU has fewer parameters

A GRU uses reset, update, and candidate gate operations. An LSTM uses input, forget, cell, and output gate operations. This generally gives a GRU fewer parameters for the same hidden size.

### Scaling experiment

An additional LSTM experiment was performed without scaling.

- Scaled LSTM MAE: approximately 3.85 ms.
- Unscaled LSTM MAE: approximately 93.91 ms.
- Persistence MAE: approximately 5.41 ms.

This demonstrates why feature scaling is important when training models on features with different numerical ranges.

### Gradient clipping

Gradient clipping limits the gradient norm during training. It helps reduce the risk of exploding gradients in recurrent neural networks.

Evidence: `evidence/task-3-recurrent-forecasters.txt`

---

## 6. Task 4 — LSTM Autoencoder for Telemetry Anomaly Detection

### Objective

Train an LSTM autoencoder using normal telemetry patterns and use reconstruction error to identify abnormal behavior.

### Configuration

- Window length: 60.
- Features: 4.
- Scoring region: last 5 time steps.
- Selected threshold: approximately `0.17842`.
- Threshold percentile: 99.5.

The autoencoder learns to reconstruct normal telemetry windows. Larger reconstruction errors indicate behavior that differs from the learned normal pattern.

### Evaluation

At the selected 99.5 percentile threshold:

- Precision: approximately 0.589.
- Recall: 0.895.
- F1: approximately 0.710.
- Incidents detected: 6 out of 6.
- False alarm episodes: 11.

All six injected incidents were detected.

The memory leak incident had a detection delay of nine minutes. The other five incidents were detected with zero-minute delay.

### Threshold sensitivity

| Percentile | Precision | Recall | F1 | False alarms |
|---|---:|---:|---:|---:|
| 99.0 | 0.560 | 0.905 | 0.692 | 21 |
| 99.5 | 0.589 | 0.895 | 0.710 | 11 |
| 99.9 | 0.633 | 0.870 | 0.733 | 3 |

The 99.9 percentile produced the highest F1 and the fewest false alarms in this experiment. The 99.5 percentile was retained as the selected configuration because it provides slightly higher recall and detects all six incidents.

Threshold selection depends on operational priorities. A production deployment should tune the threshold against representative validation data and the acceptable balance between missed incidents and false alerts.

Evidence: `evidence/task-4-lstm-autoencoder.txt`

---

## 7. Task 5 — DeepLog-Style LSTM Log Anomaly Detection

### Objective

Treat application log event IDs as sequences and predict the next event using normal sessions.

### Architecture

- Event embedding dimension: 16.
- LSTM: 2 layers.
- Hidden dimension: 64.
- History window: 5 events.
- Output: next-event vocabulary scores.
- Training: normal sessions only.
- Training duration: 12 epochs.
- Model parameters: 55,406.

The model learns normal event-transition patterns. At detection time, an event is considered suspicious when its rank is outside the allowed top-k predictions.

### Evaluation

The selected value was `k = 5`.

- Precision: 1.0.
- Recall: 1.0.
- F1: 1.0.
- False-positive rate: 0.0.

All five anomaly categories achieved recall of 1.0:

- Authentication failure.
- Checksum.
- Disk error.
- Out-of-order event.
- Timeout.

These are results on the generated lab dataset; real production performance would require evaluation on representative operational logs.

Evidence: `evidence/task-5-deeplog.txt`

---

## 8. Task 6 — Transformer Encoder Session Classifier

### Objective

Train a Transformer encoder to classify application event sessions as normal or anomalous.

### Architecture

- Token embeddings.
- Positional embeddings.
- Two Transformer encoder layers.
- Four attention heads.
- Maximum sequence length: 48.
- Class-weighted cross-entropy loss.
- Model parameters: 19,138.

Class weighting helps account for the imbalance between normal and anomalous sessions.

### Padding mask verification

Padding masks prevent padded sequence positions from affecting the model's representation.

Measured difference:

- Without the padding mask: `0.371538`.
- With the padding mask: `0.000000`.

The zero difference with masking confirms that the tested output was invariant to the added padding.

### Test results

- Precision: 1.0.
- Recall: 1.0.
- F1: 1.0.

All five anomaly categories achieved recall of 1.0.

DeepLog also achieved F1 of 1.0 on this generated dataset. The two approaches provide different detection strategies: DeepLog predicts event transitions, while the Transformer classifies complete sessions.

Evidence: `evidence/task-6-transformer.txt`

---

## 9. Task 7 — ONNX Export and Containerized Serving

### Objective

Export the trained LSTM autoencoder to ONNX, verify numerical parity, and serve it through a lightweight FastAPI container.

### ONNX export

The trained model was exported to:

`models/lstm_ae.onnx`

The export uses a dynamic batch dimension and ONNX opset 17.

The ONNX checker passed.

### PyTorch and ONNX parity

| Measurement | Maximum absolute difference |
|---|---:|
| Reconstruction | 5.96e-07 |
| Anomaly score | 1.91e-06 |

The very small differences confirm that ONNX Runtime reproduces the PyTorch model output closely for the tested inputs.

A batch of 512 windows completed ONNX Runtime inference in approximately 90.3 ms.

### Serving application

The FastAPI application is located at:

`serve/app.py`

The serving directory contains:

- `serve/app.py`
- `serve/Dockerfile`
- `serve/lstm_ae.onnx`
- `serve/ae_config.json`
- `serve/scaler.json`

The API provides:

- `GET /health` — reports service and model status.
- `POST /score` — accepts a 60-by-4 telemetry window and returns an anomaly score and decision.

The API validates input dimensions and rejects malformed requests with HTTP 422.

### Container configuration

- Image: `dl2/ae-scorer:1.0`
- Base image: `python:3.12-slim`
- Runtime: ONNX Runtime and FastAPI.
- PyTorch in runtime container: not included.
- Runtime user: UID 10001 (`svc`).
- Memory limit: 512 MiB.

The container ran successfully and its health endpoint returned an `ok` status.

### API test results

| Test | Result |
|---|---|
| Health endpoint | PASS |
| Normal telemetry window | Score 0.064672; anomaly false |
| Latency spike | Score 20.261486; anomaly true |
| Error burst | Score 45.014915; anomaly true |
| Invalid 59-row window | HTTP 422 |

### Serving performance

Measured over 100 requests:

- p50 latency: 7.5 ms.
- p95 latency: 8.4 ms.
- Maximum latency: 14.1 ms.
- Memory usage: 51.01 MiB of 512 MiB.
- CPU usage: 0.16%.

After testing, the `ae-scorer` container was stopped and removed. The model and serving files remain in the project directory.

Evidence: `evidence/task-7-onnx-container-serving.txt`

---

## 10. Final Validation

The final validation script checked the major outputs from all seven tasks.

Result: **10 out of 10 checks passed.**

The checks covered:

1. Telemetry and log generation.
2. Leakage-safe windows and scaler.
3. LSTM and GRU forecasting results.
4. Autoencoder incident detection.
5. DeepLog evaluation.
6. Transformer evaluation and mask invariance.
7. ONNX export and numerical parity.
8. Container health.
9. API anomaly decisions.
10. Malformed API request handling.

The validation confirms that the main pipeline, trained models, ONNX export, and containerized inference workflow completed successfully.

---

## 11. Important Technical Lessons

1. Chronological splitting is important for time-series evaluation.
2. Fit preprocessing scalers on training data only to avoid leakage.
3. Feature scaling can significantly improve recurrent model training.
4. GRUs can provide competitive forecasting accuracy with fewer parameters.
5. Autoencoder thresholds control the trade-off between recall and false alarms.
6. Normal-only sequence training can support next-event anomaly detection.
7. Transformer padding masks are essential when batching variable-length sequences.
8. ONNX enables model inference without including the full PyTorch training stack.
9. API validation protects inference services from malformed input.
10. Non-root containers and memory limits improve runtime isolation.

---

## 12. Evidence and Reproducibility

Task evidence is stored under `evidence/`:

- `environment-setup.txt`
- `task-1-telemetry-and-logs.txt`
- `task-2-windowing-and-scaling.txt`
- `task-3-recurrent-forecasters.txt`
- `task-4-lstm-autoencoder.txt`
- `task-5-deeplog.txt`
- `task-6-transformer.txt`
- `task-7-onnx-container-serving.txt`

The reports, configuration files, model artifacts, and scripts provide supporting implementation and evaluation details.

The final validation result was 10/10 checks passed.
