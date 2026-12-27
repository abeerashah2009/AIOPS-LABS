# Lab 21 — Securing a Cloud-Native Workload End-to-End

## Overview
Implemented an end-to-end cloud-native security lab for a Kubernetes-hosted ShopCo workload.

## Tasks Completed
1. Local Kubernetes security environment and infrastructure setup.
2. Least-privilege IAM configuration.
3. Vault secret management and access controls.
4. Policy-as-code security enforcement.
5. Kubernetes workload security validation.
6. Security testing and control verification.
7. Falco runtime threat detection with custom rules.
8. AI-assisted alert triage using Isolation Forest.

## Key Technologies
- Kubernetes and k3d
- Vault
- IAM and policy-as-code
- Falco
- Python, Pandas, scikit-learn
- Isolation Forest

## Task 8 — AI Alert Triage Results
- Dataset: 4,280 synthetic events
- Attack events: 50
- Attack windows: 4
- Flagged windows: 10
- Recall: 100%
- Precision: 40%
- Live Falco flagged windows: 1

The live model flagged the `shop-api` workload based on combined secret-access, shell-activity, process-diversity and rule-diversity signals.

## Evidence
Task evidence and generated reports are stored in:
- `evidence/`
- `results/`
- `ml/`

## Security Note
No production credentials, private keys or live secrets should be committed to this repository.
