# Lab 9 — Annotated Technical Notes

## 1. Naive Docker Image
- Built anomaly-api:naive using Python 3.12.
- Identified excessive image size, root execution, build tools and secret exposure.
- Verified API health and predictions.

## 2. Multi-stage Build
- Implemented BuildKit multi-stage Dockerfile.
- Used secret mounts for model training.
- Reduced image size from approximately 2.07 GB to 570 MB.
- Runtime uses UID 10001 and includes healthcheck and OCI labels.
- Verified secrets were absent from runtime image history.

## 3. Runtime Hardening
- Enabled read-only root filesystem.
- Added writable /tmp and /data mounts.
- Dropped Linux capabilities and enabled no-new-privileges.
- Applied CPU, memory and PID limits.

## 4. Docker Networking
- Created frontend and isolated internal backend networks.
- Connected API to Redis using Docker network DNS.
- Verified Redis access and network isolation.

## 5. Persistence and Recovery
- Used named Redis volumes.
- Tested container recreation and data persistence.
- Created and restored Redis backup archive.
- Verified incident data after restoration.

## 6. Docker Compose
- Deployed API, Redis and Prometheus.
- Configured healthchecks, dependencies, resource limits and log rotation.
- Verified Prometheus targets and API metrics.

## 7. Supply Chain Security
- Published images to local registry.
- Verified image digest consistency.
- Generated Trivy vulnerability report and CycloneDX SBOM.
- Tested the critical vulnerability gate.
- Review note: full report contained critical findings; gate ignored unfixed findings.

## 8. Operational Troubleshooting and AIOps
- Inspected container logs and log rotation.
- Diagnosed crash loop using Docker events, exit codes and restart count.
- Observed exit 137 with OOMKilled=false in memory test.
- Collected Docker resource statistics.
- Developed scripts/monitor.sh to send live CPU, memory and latency telemetry to the API.
- Baseline: normal predictions.
- Injected CPU load: anomaly predictions and exit code 2.
- Restarted API: recovered to normal predictions and exit code 0.

## Key Lessons
- Use multi-stage builds and .dockerignore to reduce image size.
- Never bake credentials into Docker images.
- Use non-root containers and least privilege.
- Apply resource limits to contain noisy workloads.
- Use named volumes and tested backups for persistent data.
- Use Docker events, logs, inspect and stats for diagnosis.
- Use image digests, SBOMs and vulnerability scanning for supply-chain visibility.
- Feed operational telemetry into anomaly detection for automated incident detection.
