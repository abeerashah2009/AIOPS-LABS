# Lab 16 — Kubernetes Cluster Security Hardening

## Overview

This lab demonstrates Kubernetes security hardening using admission policies, container image supply-chain verification, network isolation, and runtime threat detection on a local kind cluster.

## Environment

- OS: Ubuntu 24.04.5
- Kubernetes: kind, v1.35.8
- Container runtime: Docker
- Local container registry: `kind-registry:5000`

## Tasks Completed

### Task 1 — Baseline Security Audit

- Ran kube-bench and recorded the baseline.
- Remediated API server profiling by setting `--profiling=false`.
- kube-bench failures reduced from 12 to 11.
- Compared insecure and hardened Pod manifests with Kubesec.
- Kubesec scores: insecure `-39`, hardened `12`.

### Task 2 — Supply-Chain Security

- Scanned legacy and hardened container images with Trivy.
- Built a hardened web image using an unprivileged Nginx base.
- Generated an SPDX SBOM containing 69 packages.
- Signed web and curl images with Cosign.
- Verified that unsigned images are rejected by admission policy.
- Kept the private signing key out of version control.

### Task 3 — Namespace Isolation

- Enabled Pod Security Admission restricted enforcement for the `shop` namespace.
- Configured Calico NetworkPolicies.
- Allowed client-to-web application traffic and DNS.
- Verified that unauthorized lateral movement and internet egress were blocked.

### Task 4 — Kyverno Admission Policies

- Configured container hardening requirements.
- Enforced image signature verification.
- Verified that signed images are accepted and unsigned images are rejected.
- Confirmed that current web and client workloads use digest-pinned images.

### Task 5 — OPA Gatekeeper

- Created custom allowed-repository and required-label constraints.
- Verified rejection of public registry images.
- Verified rejection of Deployments missing required labels.
- Admission webhook enforcement was tested successfully.
- Note: the Helm installation initially failed; controller and webhook resources were recovered manually. The audit engine reported a K8sNativeValidation warning.

### Task 6 — Falco Runtime Threat Detection

- Installed Falco with modern eBPF.
- Configured custom rules for network tools and shell execution in the `shop` namespace.
- Verified runtime alerts for network-tool execution and shell activity.

### Task 7 — Integrated Attack Simulation

Five attack scenarios were tested:

| Scenario | Security control | Result |
|---|---|---|
| A1: Privileged Pod | Pod Security Admission | Blocked |
| A2: Unsigned trusted image | Kyverno | Blocked |
| A3: Public registry image | Gatekeeper | Blocked |
| A4: Unauthorized lateral movement | NetworkPolicy | Blocked |
| A5: Shell execution | Falco | Detected |

All five scenarios produced the expected security outcome.

## Security Report

See `security-report.md` and `evidence/security-report.md` for the integrated report.

Key results:

- kube-bench failures: 12 before, 11 after remediation.
- Hardened image Trivy HIGH/CRITICAL gate: zero findings.
- SBOM packages: 69.
- Gatekeeper constraints: 2.
- Kyverno policy reports: 30 PASS and 4 FAIL, including historical ReplicaSet reports.
- Five attack scenarios completed with no control gaps in the tested scenarios.

## Repository Structure

- `manifests/` — Kubernetes workloads, policies, and test manifests.
- `web/` — Hardened storefront image source.
- `supply-chain/` — SBOM and supply-chain artifacts.
- `evidence/` — Task summaries, test outputs, and security evidence.
- `falco-values.yaml` — Falco configuration.
- `cosign.pub` — Public image-verification key.
- `attack-sim.sh` — Attack simulation script.
- `make-report.sh` — Security report generator.

## Re-running the Report

From the lab directory:

```bash
./make-report.sh
```

## Security Notes

- Private signing keys, environment files, and credentials must not be committed.
- `cosign.key` and `.env` are excluded through `.gitignore`.
- The public verification key `cosign.pub` is safe to include.
- This lab uses a local kind environment for educational testing.
