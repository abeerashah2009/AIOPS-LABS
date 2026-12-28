# Lab 14 - Kubernetes Security Hardening and Auditing

## Overview

This lab demonstrates Kubernetes security auditing, RBAC hardening, Pod Security Admission, network policies, container supply-chain verification, policy-as-code enforcement, and runtime threat detection.

## Tasks Completed

1. CIS Kubernetes benchmark assessment and Kubescape NSA baseline scan.
2. RBAC investigation, removal of insecure access, and least-privilege service account configuration.
3. Container hardening using non-root execution, restricted security contexts, and resource controls.
4. Network segmentation using Kubernetes NetworkPolicies.
5. Image vulnerability scanning, SBOM generation, Cosign signing and verification, and digest-pinned deployment.
6. Policy-as-code enforcement using Gatekeeper and Kyverno.
7. Runtime monitoring using Falco with modern eBPF.
8. Pod Security Admission, control-plane hardening, and final security reassessment.

## Key Results

- kube-bench FAIL findings reduced from 8 to 5.
- Control-plane profiling checks 1.2.15, 1.3.2, and 1.4.1 passed after hardening.
- Kubescape NSA compliance improved from 75.30% to 76.89%.
- Pod Security Admission rejected a privileged pod in `legacy-tools`.
- Kyverno enforced registry, image-tag, and resource-limit policies.
- Falco detected the configured package-manager and shop-namespace shell activity.
- The shop API deployment used a digest-pinned container image.

## Environment

- Ubuntu 24.04.5 LTS
- Kubernetes v1.35.8
- kind
- kubectl
- Docker
- kube-bench
- Kubescape
- Trivy, Grype, Syft, Cosign
- Gatekeeper, Kyverno, Falco

## Evidence

- `evidence/` - task verification outputs.
- `manifests/` - Kubernetes manifests.
- `policies/` - Gatekeeper and Kyverno policies.
- `supply-chain/` - SBOM, public signing key, and scan evidence.
- `falco/` - Falco configuration and custom rules.
- `reports/` - benchmark and compliance reports.

## Known Limitations

- The kind cluster uses kindnet; Calico was not installed.
- Kubescape scan coverage was 83% (24 of 26 controls evaluated).
- Administrative Roles (C-0035) remained failed in both scans.
- Grype reported two HIGH vulnerabilities without available fixed versions.
- Falco's built-in terminal-shell alert was not confirmed during testing.

## Security

Private signing keys, credentials, access tokens, and environment files must not be committed to this repository.
