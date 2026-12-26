# Lab 13 – Kubernetes and Cloud Native Associates II

## Project
Operating a cloud-native AIOps scoring platform on a multi-node Kubernetes cluster.

## Architecture
- Three-node kind cluster with Calico networking and zone labels.
- Python scoring API packaged as a non-root container.
- Kubernetes ConfigMap and Secret-based configuration.
- Redis StatefulSet with persistent volume storage.
- Topology spread, batch workloads, CronJob, and PodDisruptionBudget.
- NGINX Ingress and namespace/pod-scoped NetworkPolicies.
- Least-privilege ServiceAccount, Role, and RoleBinding.
- Pod Security Admission restricted enforcement.
- Metrics Server and CPU-based Horizontal Pod Autoscaler.
- Prometheus scraping, alert rules, and monitoring NetworkPolicy.

## Tasks completed
1. Built and locally tested the scoring API container.
2. Created the namespace, resource controls, configuration, and secret reference.
3. Configured topology spread, scheduling constraints, retraining Job, and drift CronJob.
4. Tested rolling updates, rollback, PodDisruptionBudget, and node drain recovery.
5. Deployed Redis with persistent storage and verified counter persistence after pod recreation.
6. Configured ingress and network policies; verified allowed and denied traffic.
7. Configured least-privilege RBAC and restricted Pod Security Admission.
8. Installed Metrics Server and Prometheus, tested HPA scale-out, verified metrics and alert rules.

## Final verification
- Kubernetes nodes: 3 Ready.
- Scorer deployment: 3/3 Ready.
- Scorer image version: 1.1.0.
- Redis: Running; persistent counter verified.
- HPA: 3 minimum / 6 maximum; returned to 3 replicas after load test.
- Prometheus: 1/1 Running; 3 scorer targets UP.
- Prometheus alert rules: ScorerTargetDown and ScorerHighAnomalyRate healthy.
- Anomaly test: value 7.5 against threshold 3.0 returned anomaly=true.
- Prometheus scorer_anomalies_total: 21 on the tested pod.
- NetworkPolicies: 5 present.

## Repository layout
- `app/` – scoring application and Dockerfile.
- `k8s/` – Kubernetes manifests and patches.
- `evidence/` – task summaries and validation outputs.

## Security notes
- Runtime API token is stored in a Kubernetes Secret and is not included in this repository.
- Do not commit credentials, private keys, certificates, generated tokens, local environments, or cluster runtime data.
