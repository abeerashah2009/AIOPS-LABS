# Task 6: Package and Serve the Champion Model as a Container

## Champion model export
- Model: infra-anomaly-detector
- Version: 1
- Alias: champion
- Candidate: iforest_n200_s1024
- Threshold: 0.4866032307
- Feature window: 30 observations
- Feature count: 19

## Container
- Image: aiops/anomaly-svc:1.0
- Base image: python:3.12-slim
- Service: FastAPI
- Port: 8000
- Model mounted read-only at /app/model
- Docker health status: healthy

## Model availability failure test
- Started container without model volume.
- /health returned HTTP 503.
- Error correctly identified missing /app/model/metadata.json.
- Restarted container with read-only model volume.
- /health returned status ok, model version 1.
- Prometheus anomaly_model_loaded metric returned 1.0.

## Scoring results
- Normal window (row 14400): score 0.406891, threshold 0.486603, anomaly=false
- Latency incident (row 15247): score 0.530319, threshold 0.486603, anomaly=true

## Invalid input tests
- Missing latency_ms: rejected with validation error.
- Only 3 observations: rejected by minimum-length validation.
- Reversed timestamps: rejected with HTTP 400.

## Train/serve consistency
- Rows tested: 14500, 15321, 17777, 20000
- Maximum absolute offline/online score difference: 0.0
- src/features.py and service/features.py are identical.

## Result
Champion model successfully exported, packaged, mounted, and served.
Prometheus metrics endpoint: /metrics.
