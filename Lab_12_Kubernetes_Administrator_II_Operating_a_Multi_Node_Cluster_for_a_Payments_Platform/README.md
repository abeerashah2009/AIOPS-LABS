# Lab 12 – Kubernetes Administrator II
## Operating a Multi-Node Cluster for a Payments Platform

### Environment
- Ubuntu 24.04.5, Docker, kind and kubectl
- Kubernetes v1.35.8
- Cluster: ops (one control-plane, two workers)
- Namespace: payments

### Tasks Completed
1. Cluster administration and control-plane operations.
2. User authentication, RBAC and service-account permissions.
3. Resource governance using quotas, LimitRanges, labels and taints.
4. Persistent storage using PVCs and a Retain StorageClass.
5. Network segmentation with Kubernetes NetworkPolicies.
6. Pod disruption management using a PodDisruptionBudget.
7. etcd snapshot backup and disaster recovery.
8. Metrics Server installation, fault injection, troubleshooting and recovery.

### Task 8 Break-Fix Results
- Restored the missing kubelet configuration on ops-worker2.
- Corrected the reports container image tag.
- Corrected the reports Service selector.
- Reduced the worker Deployment memory request from 64Gi to 64Mi.
- Set APP_MODE=prod and kept the crashy test container running.
- Verified all three debug Deployments available and reports endpoint populated.
- Verified node metrics using kubectl top nodes.

### Automated etcd Backup
- CronJob: kube-system/etcd-backup
- Schedule: every five minutes
- Snapshot: /var/backups/etcd/etcd-latest.db on the control-plane node
- Manual backup Job completed and snapshot integrity checked with etcdutl.

### Evidence
See the evidence/ directory for task-by-task command output and validation records.
Manifests used for the break-fix and automated backup are in manifests/.

### Backup Resilience Note
The CronJob stores snapshots on the control-plane node. Production deployments should also copy encrypted backups to independent off-node storage, apply retention/versioning, restrict access, and periodically test restoration.
