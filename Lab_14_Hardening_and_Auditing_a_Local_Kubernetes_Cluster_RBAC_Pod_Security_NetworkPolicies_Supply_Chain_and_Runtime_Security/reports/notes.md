# Baseline Kubernetes Security Assessment

## Environment
- Kubernetes: v1.35.8
- Cluster: kind (single control-plane node)
- Benchmark: CIS Kubernetes Benchmark 2.0
- Tool: kube-bench v0.17.0

## kube-bench baseline
- PASS: 54
- FAIL: 8
- WARN: 44
- INFO: 0

This is the pre-hardening baseline. Findings will be compared
with the post-hardening assessment.

## Audit logging
API server audit logging is enabled. The audit configuration
and namespace creation event are recorded in evidence.
