# Lab 5: Multi-Standard Cloud Security Review — CIS, NIST and CSA CCM

## Overview

This project performs a multi-layer cloud security assessment across Linux host configuration, Docker container security, Kubernetes workloads, and Terraform Infrastructure as Code (IaC).

The assessment combines security benchmarks, vulnerability scanners, policy-as-code testing, remediation, risk acceptance, and consolidated compliance reporting.

## Objectives

- Assess Linux host security against CIS recommendations.
- Review Docker daemon configuration and container image security.
- Assess Kubernetes cluster and workload security.
- Apply Kubernetes Pod Security Admission and Network Policies.
- Identify Infrastructure-as-Code security misconfigurations.
- Build custom Rego policies using Conftest.
- Remediate Terraform security findings and document accepted risks.
- Map findings to common security themes and generate a consolidated report.

## Technology Stack

| Area | Tools |
|---|---|
| Host security | OpenSCAP, SCAP Security Guide, Lynis |
| Container security | Docker, Docker Bench Security, Trivy |
| Kubernetes | Kind, kubectl, kube-bench, Kubescape |
| Infrastructure as Code | Terraform, Checkov, Trivy, KICS |
| Policy as Code | Conftest, Open Policy Agent, Rego |
| Reporting | Python, JSON, CSV, Markdown |
| Operating system | Ubuntu |

## Project Structure

```text
Lab_5_Multi_Standard_Cloud_Security_Review_CIS_NIST_CSA_CCM/
├── docker/
│   ├── Dockerfile.legacy
│   ├── Dockerfile.hardened
│   └── index.html
├── evidence/
│   ├── host/
│   ├── docker/
│   ├── k8s/
│   ├── iac/
│   └── report/
├── iac/
│   └── terraform/
│       └── main.tf
├── k8s/
│   ├── kube-bench-job.yaml
│   ├── legacy-app.yaml
│   ├── payments-app.yaml
│   └── psa-probe.yaml
├── policy/
│   ├── k8s/
│   │   └── workload.rego
│   └── terraform/
│       ├── org.rego
│       └── org_test.rego
├── scripts/
│   ├── build_report.py
│   └── mapping.json
├── .gitignore
└── README.md
```

## Tasks and Implementation

### Task 1 — Host Security Baseline

- Installed SCAP Security Guide v0.1.76.
- Performed an OpenSCAP CIS Level 1 Server assessment.
- Initial assessment recorded 143 failures and 166 passes.
- Applied SSH configuration and network sysctl hardening.
- Final assessment recorded 133 failures.
- Lynis hardening index improved from 59 to 60.
- Documented justified deviations required for container networking.

Evidence: `evidence/host/`

### Task 2 — Container Runtime and Image Security

- Compared intentionally insecure and hardened Dockerfiles.
- Reviewed Docker Bench Security findings.
- Hardened Docker daemon configuration and log rotation.
- Used a non-root application container.
- Applied read-only filesystem, dropped Linux capabilities, resource restrictions and no-new-privileges.
- Compared legacy and unprivileged Nginx images with Trivy.

Evidence: `evidence/docker/`

### Task 3 — Kubernetes Security Baseline

- Created a Kind Kubernetes v1.35.8 cluster.
- Deployed an intentionally insecure legacy workload for security assessment.
- Reviewed Kubernetes security controls using kube-bench.
- Scanned the cluster and workload manifests using Kubescape NSA.
- Identified workload, privilege, hostPath, secret-handling and RBAC risks.

Evidence: `evidence/k8s/`

**Assessment limitation:** kube-bench could not automatically detect the Kubernetes version in this environment and used its v1.18 fallback. Its recorded results are preliminary and must not be treated as a validated CIS v1.35.8 assessment.

### Task 4 — Kubernetes Hardening

- Created a dedicated payments namespace.
- Enforced restricted Pod Security Admission.
- Configured a non-root Nginx workload.
- Applied read-only root filesystem and dropped capabilities.
- Configured resource requests and limits.
- Added default-deny network policies and restricted ingress.
- Verified successful workload rollout and HTTP response.
- Verified that a privileged test workload was denied.
- Kubescape payments manifest assessment reached 100% compliance.

Evidence: `evidence/k8s/`

### Task 5 — Infrastructure-as-Code Review

- Created an insecure Terraform baseline for cloud resources.
- Validated Terraform configuration and generated a plan.
- Scanned the configuration using Checkov, Trivy and KICS.
- Compared findings across scanners.
- Mapped selected security findings to framework control references.

No real AWS infrastructure was deployed.

Evidence: `evidence/iac/`

### Task 6 — Policy-as-Code

Created custom Rego policies for Terraform and Kubernetes.

Terraform policy coverage includes:

- Public SSH exposure.
- Unencrypted RDS storage.
- Publicly accessible RDS.
- Missing mandatory resource tags.
- Wildcard IAM permissions.

Kubernetes policy coverage includes:

- Privileged containers.
- Missing memory limits.
- HostPath volumes.
- Literal secret environment variables.
- Cluster-admin access assigned to ServiceAccounts.

Results:
- Terraform policy tests: 6 passed.
- Kubernetes policy testing identified five legacy workload violations.

Evidence: `policy/` and `evidence/`

### Task 7 — IaC Remediation and Risk Acceptance

Remediated Terraform configuration by applying:

- Encryption for storage resources.
- KMS key configuration and rotation.
- Restricted security group rules.
- Private RDS configuration.
- Managed database credentials.
- Improved backup and deletion protection.
- Least-privilege IAM permissions.
- Mandatory resource tags.

Re-ran security scanners and recorded residual findings in the risk register.

Conftest after-remediation: 5 tests passed.

Residual findings and accepted risks are documented in:

`evidence/iac/risk-register.md`

### Task 8 — Multi-Standard Mapping and Reporting

Implemented a Python reporting pipeline to consolidate security findings.

Components:

- `scripts/mapping.json` — ordered security themes and classification patterns.
- `scripts/build_report.py` — finding collection, classification and report generation.
- `evidence/report/findings.csv` — consolidated findings.
- `evidence/report/summary.json` — machine-readable summary.
- `evidence/report/control-matrix.md` — control mapping matrix.
- `evidence/report/analysis.md` — assessment analysis.

Results:

- 553 findings collected from 9 evidence sources.
- Unmapped findings reduced from 88 to 78 after improving classification patterns.
- Secure configuration was the highest failure theme, with 111 failures.
- Host findings accounted for 90 failures within that theme.

## Security Controls and Engineering Decisions

The project applies layered security controls:

- Least privilege for IAM and Kubernetes permissions.
- Encryption at rest for infrastructure resources.
- Restricted network exposure.
- Non-root container execution.
- Read-only container filesystems.
- Linux capability reduction.
- Kubernetes Pod Security Admission.
- Kubernetes Network Policies.
- Infrastructure policy validation.
- Risk documentation and exception tracking.

Some environment-specific deviations were documented:

1. IP forwarding was retained because container networking requires it.
2. Global Docker no-new-privileges was not enabled because of Kind compatibility; it was applied to the hardened application container.
3. Kind image pulls encountered proxy connectivity issues; local image import was used for the hardened workload.
4. kube-bench version detection fallback means its results are preliminary.
5. Terraform plans were reviewed but not applied to real AWS infrastructure.

## Evidence

Task evidence is organized by assessment layer:

- `evidence/host/` — OpenSCAP and Lynis results.
- `evidence/docker/` — Docker Bench and Trivy results.
- `evidence/k8s/` — Kubernetes assessment, policy and workload verification.
- `evidence/iac/` — Terraform scanner results and risk register.
- `evidence/report/` — consolidated findings and analysis.
- `evidence/annotated-notes.md` — detailed task-by-task technical notes.

## Reproducibility

The reporting script can be executed from the project directory:

```bash
python3 scripts/build_report.py
```

Validate the generated JSON files:

```bash
jq empty scripts/mapping.json
jq empty evidence/report/summary.json
```

Validate Python syntax:

```bash
python3 -m py_compile scripts/build_report.py
```

Run Terraform validation from the Terraform directory after initializing the required provider:

```bash
terraform fmt -check
terraform validate
```

Run the Terraform policy tests:

```bash
conftest verify --policy policy/terraform
```

## Conclusion

This project demonstrates a practical multi-layer cloud security assessment workflow, covering host hardening, container security, Kubernetes workload protection, Terraform scanning, policy-as-code enforcement, risk acceptance and automated reporting.

The resulting evidence provides a structured record of identified risks, applied remediations, validation results and remaining assessment limitations.
