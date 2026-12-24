# Lab 5 — Annotated Technical Notes

## Project
Multi-Standard Cloud Security Review — CIS, NIST SP 800-53 Rev. 5 and CSA CCM v4.

## Task 1 — Host Security Baseline
- Installed and used SCAP Security Guide v0.1.76.
- Executed OpenSCAP CIS Level 1 Server assessment.
- Initial result: 143 failures and 166 passes.
- Applied SSH and network sysctl hardening.
- Final OpenSCAP result: 133 failures.
- Lynis hardening index improved from 59 to 60.
- Preserved Docker/Kubernetes-required IP forwarding as a documented deviation.
- Evidence: `evidence/host/`.

## Task 2 — Container Runtime and Image Security
- Compared legacy and hardened Dockerfiles.
- Reviewed Docker Bench Security results.
- Hardened Docker daemon logging and runtime settings.
- Used a non-root application container with read-only filesystem, dropped capabilities, resource limits and no-new-privileges.
- Compared legacy and unprivileged Nginx images using Trivy.
- Evidence: `evidence/docker/`.

## Task 3 — Kubernetes Security Baseline
- Created a Kind Kubernetes v1.35.8 cluster.
- Deployed an intentionally insecure legacy workload for assessment.
- Reviewed Kubernetes CIS controls using kube-bench.
- Used Kubescape NSA framework against the cluster and legacy manifest.
- Documented workload security issues, RBAC risks and assessment limitations.
- kube-bench version detection fallback assumed v1.18; its results are preliminary, not a validated v1.35.8 benchmark.
- Evidence: `evidence/k8s/`.

## Task 4 — Kubernetes Hardening
- Created a payments namespace with Pod Security Admission restricted enforcement.
- Deployed a non-root Nginx workload with read-only root filesystem, dropped capabilities and resource limits.
- Added default-deny network policies and restricted ingress.
- Verified successful rollout and HTTP response.
- Confirmed that a privileged test workload was denied by Pod Security Admission.
- Kubescape payments manifest assessment reached 100% compliance.
- Evidence: `evidence/k8s/`.

## Task 5 — Infrastructure-as-Code Review
- Created an intentionally insecure Terraform baseline.
- Ran Terraform formatting, validation and plan.
- Scanned Terraform using Checkov, Trivy and KICS.
- Compared scanner findings and mapped selected controls to security frameworks.
- No real AWS infrastructure was deployed.
- Evidence: `evidence/iac/`.

## Task 6 — Policy-as-Code
- Created custom Rego policies for Terraform and Kubernetes.
- Added tests for encryption, network exposure, IAM privileges and mandatory tags.
- Tested legacy and hardened Kubernetes manifests.
- Terraform policy tests: 6 passed.
- Kubernetes policy identified five legacy workload violations.
- Evidence: `policy/terraform/`, `policy/k8s/` and `evidence/iac/`.

## Task 7 — IaC Remediation and Risk Acceptance
- Hardened Terraform resources, including S3, RDS, EBS, security groups and IAM.
- Enabled encryption, restricted network exposure and least-privilege permissions.
- Re-ran Checkov, Trivy, KICS and Conftest.
- Conftest after-remediation: 5 tests passed.
- Documented remaining scanner findings and accepted risks in `evidence/iac/risk-register.md`.
- Terraform validation passed. No real AWS apply was performed.

## Task 8 — Multi-Standard Mapping and Reporting
- Created ordered control themes in `scripts/mapping.json`.
- Added secrets management as the first theme.
- Implemented classification and theme-status logic in `scripts/build_report.py`.
- Unit-tested classification and status functions.
- Generated consolidated CSV, Markdown matrix and JSON summary.
- Initial report: 553 findings from 9 evidence sources.
- Improved mapping reduced unmapped findings from 88 to 78.
- Highest failure theme: secure configuration, with 111 failures.
- Highest failure layer in that theme: host, with 90 failures.
- Analysis: `evidence/report/analysis.md`.

## Important Technical Deviations
- Kind image pulls were affected by the host proxy configuration; local image import was used for the hardened workload.
- Global Docker no-new-privileges was not enabled because of Kind compatibility; the hardened application container uses it individually.
- IP forwarding was retained because container networking depends on it.
- kube-bench results are preliminary due to version auto-detection fallback.
- Residual IaC scanner findings and accepted risks are documented in the risk register.

## Evidence and Reproducibility
All task evidence is stored under `evidence/`. Scripts, Terraform, Kubernetes manifests and Rego policies are stored in their respective project directories.

Do not commit credentials, private keys, Terraform state, binary plans or downloaded tool binaries.
