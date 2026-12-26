# Lab 13 – Task Evidence Summary

## Task 1 – Containerised scorer
- Python scoring API and Dockerfile created.
- Container configured to run as UID 10001.
- Local endpoint, readiness, authentication, and scoring tests passed.
- Images built as aiops/scorer:1.0.0 and aiops/scorer:1.1.0.

## Task 2 – Namespace and configuration
- Namespace `aiops` created with team label.
- ResourceQuota and LimitRange applied.
- ConfigMap and Kubernetes Secret reference configured.
- Three scorer replicas became ready.

## Task 3 – Scheduling and batch workloads
- Zone topology spread configured.
- Batch taint/toleration scheduling tested.
- Retraining Job completed 3/3.
- Drift CronJob tested and suspended after validation.

## Task 4 – Availability and rollout
- Rolling update to version 1.1.0 completed.
- Broken image rollout tested and rollback succeeded.
- PodDisruptionBudget configured.
- Worker drain/uncordon and recovery tested.
- Three scorer replicas and service endpoints verified.

## Task 5 – Persistent Redis
- Redis StatefulSet and PVC deployed.
- PVC reached Bound state.
- Scoring counter incremented.
- Redis pod recreation verified counter persistence.

## Task 6 – Ingress and network security
- NGINX Ingress controller installed.
- Host-based ingress returned HTTP 200.
- Four application NetworkPolicies tested.
- Ingress/probe traffic allowed; unauthorized Redis access denied.

## Task 7 – RBAC and Pod Security
- Least-privilege observer ServiceAccount and RoleBinding created.
- Permitted reads succeeded; secret access and destructive operations denied.
- Restricted Pod Security Admission enforced.
- Non-compliant pod rejected as expected.

## Task 8 – Metrics, autoscaling, and monitoring
- Metrics Server API became Available; node/pod metrics verified.
- HPA configured for 3–6 replicas at 60% CPU target.
- Load test scaled scorer from 3 to 6 replicas; it later returned to 3.
- Prometheus deployed and scraped 3 scorer targets successfully.
- Monitoring NetworkPolicy added; 5 total NetworkPolicies verified.
- Both alert rules loaded with health `ok`.
- Scoring value 7.5 exceeded threshold 3.0 and returned `anomaly=true`.
- Scorer metric `scorer_anomalies_total` reached 21 on the tested pod.
- Final: 3 Kubernetes nodes Ready, scorer 3/3 Ready, Redis Running, Prometheus 1/1 Running.

No API token or credential values are recorded in this evidence.
