# RackVision: Computer Vision Object Detection on CPU

## Project Overview

RackVision is an end-to-end computer vision project that detects three custom objects in data-centre rack camera images:

- `status_led`
- `warning_sign`
- `cable_tag`

The project covers dataset generation, annotation validation, object detection, transfer learning, model evaluation, ONNX optimisation, container deployment, load testing and input-drift monitoring.

The implementation runs on an Ubuntu 24.04 CPU-based environment.

## Technology Stack

- Python 3.12
- PyTorch and TorchVision
- Ultralytics YOLOv8
- OpenCV, NumPy and Pillow
- ONNX and ONNX Runtime
- FastAPI
- Docker
- Prometheus metrics
- Linux and Bash

## Project Tasks

### Task 1 — Dataset Generation and QA

Generated a reproducible synthetic rack-camera dataset with three custom object classes.

- 300 training images
- 60 validation images
- 60 test images
- YOLO-format annotations
- Dataset validation and quarantine of intentionally corrupted samples
- Random seed: 42

Final dataset QA completed successfully.

### Task 2 — IoU and Non-Maximum Suppression

Implemented vectorised Intersection over Union and Non-Maximum Suppression independently.

Validated against TorchVision using hand-calculated cases and random bounding boxes.

Tests passed for IoU thresholds 0.3, 0.5 and 0.7.

### Task 3 — Pretrained Model Inspection

Inspected the COCO-pretrained YOLOv8n model.

- 3,157,200 parameters
- 80 COCO classes
- Raw output at 320 × 320: `(1, 84, 2100)`

Confirmed that the original COCO detection head does not provide the required custom rack classes.

### Task 4 — Transfer Learning

Prepared and smoke-tested the YOLOv8n training pipeline with rack-specific augmentation.

The full training run was manually stopped after 2 of the planned 25 epochs because of the available time and CPU resources.

The resulting checkpoint is retained for evaluation and deployment experiments.

**Limitation:** this short training run is not sufficient to establish production-level detection reliability.

### Task 5 — Evaluation and Quality Gate

Clean test-set results:

| Metric | Result |
|---|---:|
| mAP50 | 0.9903 |
| mAP50–95 | 0.8344 |
| Precision | 1.0000 |
| Recall | 0.3599 |

The configured mAP quality gate passed. However, recall is low, so the detector is not considered production-ready.

### Task 6 — ONNX Export and Runtime

Exported the trained detector to ONNX and implemented framework-free inference using NumPy, Pillow and ONNX Runtime.

- ONNX input: `(1, 3, 320, 320)`
- ONNX output: `(1, 7, 2100)`
- CPU provider: ONNX Runtime CPUExecutionProvider
- PyTorch and ONNX detection counts: 1,885 each
- Matched detections at IoU ≥ 0.8: 90.50%
- PyTorch average: 57.05 ms/image
- ONNX Runtime average: 44.02 ms/image
- ONNX speed improvement: 29.6%

### Task 7 — Containerised Inference API

Packaged the ONNX inference engine as a FastAPI microservice.

Implemented:

- Docker container running as a non-root user
- `/healthz` health endpoint
- `/predict` image inference endpoint
- Prometheus metrics
- Invalid-input handling
- Container health check and resource limits

Service verification completed successfully.

### Task 8 — Robustness, Load Testing and Drift Detection

Generated a degraded test set using low light, blur and sensor noise.

Clean versus shifted results:

| Metric | Clean | Shifted |
|---|---:|---:|
| mAP50 | 0.9903 | 0.7471 |
| mAP50–95 | 0.8344 | 0.5554 |
| Precision | 1.0000 | 1.0000 |
| Recall | 0.3599 | 0.1250 |

The largest class-level AP50 reduction was for `cable_tag`:

- Clean AP50: 0.9809
- Shifted AP50: 0.3897

Load testing:

| Metric | Clean | Shifted |
|---|---:|---:|
| Requests | 120 | 120 |
| Errors | 0 | 0 |
| Throughput | 20.3 RPS | 16.4 RPS |
| Client p95 latency | 266.6 ms | 378.2 ms |
| Empty prediction rate | 71.7% | 98.3% |

Implemented a label-free brightness drift monitor using the training images as the reference distribution.

- Clean batch: no drift detected.
- Shifted batch: drift detected.
- Shifted outlier fraction: 100%.
- Drift threshold: 20% of images beyond 3 standard deviations.

## Incident Response

Low-light input degradation was detected by the brightness monitor and Prometheus metrics.

Short-term mitigation is to alert operators and route uncertain or empty predictions to human review.

The recommended long-term improvement is to add realistic low-light, blur and sensor-noise augmentation, retrain using training data only, and repeat clean and shifted quality evaluation.

## Evidence

Task-by-task logs and verification results are stored in the `evidence/` directory.

Important result files include:

- `metrics_test.json`
- `metrics_shifted.json`
- `metrics_comparison.json`
- `operating_point.json`
- `load_clean.json`
- `load_shifted.json`
- `drift_clean.json`
- `drift_shifted.json`

## Limitations and Future Improvements

The training run completed only two epochs. Although the mAP results are high, recall remains insufficient, and degraded lighting further reduces detection performance.

Future work should include:

1. Complete longer transfer-learning training.
2. Improve recall across all three classes.
3. Add realistic environmental augmentation.
4. Repeat evaluation on independent camera data.
5. Revalidate deployment quality gates before production use.

## Conclusion

This project demonstrates an end-to-end CPU-based computer vision workflow, from synthetic dataset creation to ONNX inference, Docker deployment, performance testing and label-free drift detection.

It also documents model limitations and measurable degradation under environmental shifts.
