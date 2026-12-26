# Kubernetes Cluster Security Assessment

**Date:** 2026-12-26T19:24:10+00:00
**Environment:** kind Kubernetes cluster

## 1. Baseline audit
- kube-bench failures before remediation: 12
- kube-bench failures after remediation: 11
- API server profiling disabled successfully.
- Kubesec insecure manifest score: -39.
- Kubesec hardened manifest score: 12.

## 2. Supply-chain security
- Hardened image Trivy HIGH/CRITICAL gate: 0 findings.
- SBOM packages: 69
- Web and curl images signed with Cosign.
- Unsigned image admission rejected by Kyverno.

## 3. Namespace isolation
- Pod Security Admission: restricted.
- NetworkPolicies: 4
- Client-to-web traffic allowed.
- Intruder-to-web and client-to-internet traffic blocked.

## 4. Kyverno admission
- Enforcing policies: 2.
- Policy report PASS results (including historical reports): 30
- Policy report FAIL results (including historical reports): 4
- Current web/client workloads successfully rolled out with digest-pinned images.
- Unsigned image rejected.

Historical ReplicaSet policy-report failures are retained in the totals; they do not represent the current running Pods.

## 5. OPA Gatekeeper
- Constraints: 2
- Public registry image denied.
- Deployment missing required labels denied.
- Admission webhook verified. Audit engine reported a K8sNativeValidation warning.

## 6. Falco runtime detection
- Custom SHOP alerts in the last 30 minutes: 1
- Network-tool and shell detection rules configured.
- Shell execution in the web Pod detected.

## 7. Integrated attack simulation

A1 BLOCKED_BY_PSA
A2 BLOCKED_BY_KYVERNO
A3 BLOCKED_BY_GATEKEEPER
A4 BLOCKED_BY_NETWORKPOLICY
A5 FALCO_DETECTED

**Control gaps:** None detected in the five tested scenarios

## Evidence
See the evidence/ directory for task summaries, audit outputs, admission tests, network tests and Falco alerts.
