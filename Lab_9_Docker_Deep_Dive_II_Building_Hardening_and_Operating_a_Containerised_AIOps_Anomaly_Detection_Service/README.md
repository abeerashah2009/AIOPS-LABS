# Docker Deep Dive II: Containerised AIOps Anomaly Detection

## Overview
This lab demonstrates how to build, secure, deploy, monitor and troubleshoot a containerised machine-learning anomaly-detection service.

The application uses FastAPI and Scikit-learn IsolationForest to classify telemetry containing CPU utilisation, memory utilisation and latency.

## Lab Tasks

| Task | Implementation |
|---|---|
| 1 | Naive Docker image and security review |
| 2 | Multi-stage BuildKit image |
| 3 | Hardened runtime and read-only filesystem |
| 4 | Frontend and isolated backend networks |
| 5 | Redis persistence, backup and restore |
| 6 | Docker Compose with Prometheus |
| 7 | Local registry, digests, Trivy and SBOM |
| 8 | Operational troubleshooting and AIOps monitoring |

## Architecture
- FastAPI anomaly-detection API
- Scikit-learn IsolationForest model
- Redis persistence and prediction caching
- Prometheus metrics collection
- Docker Compose orchestration
- Local Docker registry
- Trivy vulnerability scanning
- CycloneDX SBOM

## Security
- Multi-stage Docker builds
- BuildKit secret mounts
- Non-root runtime user (10001)
- Read-only root filesystem
- Dropped Linux capabilities
- No-new-privileges security option
- CPU, memory and PID limits
- Docker log rotation
- Excluded secrets and unnecessary build context

## AIOps Monitoring
The `scripts/monitor.sh` script collects container CPU and memory utilisation and API health latency. It sends telemetry to `/predict`, reports normal or anomalous predictions, and exits with code 2 when an anomaly is detected.

The injected CPU incident was detected, and restarting the API restored normal predictions.

## Evidence
Task evidence is stored in the `evidence/` directory.

## Reports
Supply-chain reports are stored in `reports/`:
- Trivy vulnerability report
- CycloneDX SBOM
- Image digest
- Vulnerability gate result

## Backup
Redis backup archive is stored in `backups/`.

## Technical Notes
See `LAB-9-ANNOTATED-NOTES.md` for task-by-task implementation notes and verification details.
