LAB 15: MULTI-TIER KUBERNETES APPLICATION
=========================================

OBJECTIVE
---------
Deploy, configure, troubleshoot, secure and autoscale a
multi-tier application using Kubernetes, Helm and Kustomize.

ENVIRONMENT
-----------
- Ubuntu 24.04
- Docker
- Kubernetes (kind cluster)
- 1 Control Plane + 2 Worker Nodes
- Calico CNI
- MetalLB
- ingress-nginx
- metrics-server
- Helm and Kustomize

TASK 1: CLUSTER BOOTSTRAP
-------------------------
- Created three-node kind cluster.
- Installed Calico CNI.
- Configured metrics-server.
- Installed MetalLB.
- Configured ingress-nginx LoadBalancer.

TASK 2: API AND REDIS
---------------------
- Built Flask API Docker image.
- Implemented health, readiness and API endpoints.
- Deployed Redis using Kustomize.
- Configured Redis password authentication.
- Imported images into all kind nodes.

TASK 3: HELM DEPLOYMENT
-----------------------
- Created shop Helm chart.
- Deployed API and frontend.
- Configured ConfigMaps and Redis Secret reference.
- Added startup, readiness and liveness probes.
- Configured non-root container security.
- Exposed application through Ingress.

TASK 4: INGRESS AND PROBES
--------------------------
- Tested application through ingress.
- Simulated Redis outage.
- Verified API readiness failure.
- Observed ingress 502 response.
- Restored Redis and verified recovery.

TASK 5: HELM TROUBLESHOOTING
----------------------------
- Tested failed image upgrade.
- Investigated incorrect Redis hostname.
- Inspected pod events and application logs.
- Performed Helm rollback.
- Applied corrected configuration.

TASK 6: RBAC
------------
- Created ci-deployer ServiceAccount.
- Configured least-privilege Role and RoleBinding.
- Configured namespace-scoped viewer access.
- Verified allowed and denied permissions.
- Disabled automatic API ServiceAccount token mounting.

TASK 7: NETWORK POLICIES
------------------------
- Applied default-deny ingress and egress.
- Allowed DNS traffic.
- Allowed ingress controller to frontend.
- Allowed frontend to API.
- Allowed API to Redis.
- Verified unauthorized traffic was blocked.

TASK 8: AUTOSCALING AND ROLLBACK
--------------------------------
- Enabled API Horizontal Pod Autoscaler.
- Configured minimum 2 and maximum 4 replicas.
- Generated CPU load through ingress.
- Updated application greeting using Helm.
- Verified configuration-driven rollout.
- Rolled back to previous Helm revision.
- Verified restored greeting and HPA.

VALIDATION
----------
Validation script result:
24 PASSED
0 FAILED

Run validation:
bash ~/k8s-lab/validate.sh

EVIDENCE
--------
All task evidence is saved in the evidence/ directory.

- task-0-environment.txt
- task-1-cluster-bootstrap.txt
- task-2-api-redis-kustomize.txt
- task-3-helm-chart.txt
- task-4-ingress-probes.txt
- task-5-helm-upgrade-troubleshooting.txt
- task-6-rbac.txt
- task-7-networkpolicies.txt
- task-8-hpa-rollout-rollback.txt

NOTES
-----
- stern was unavailable; rollout was verified using Helm history
  and the API response instead.
- Optional Challenge Extension was not implemented.
- Cluster retained for further review.
