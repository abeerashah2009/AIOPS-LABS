# Task 8 - Final Hardening and Reassessment

## 8.1 Pod Security and Control Plane

- Applied Pod Security Admission baseline enforcement to `legacy-tools`.
- Server-side test confirmed a privileged pod is rejected by baseline policy.
- Applied default-deny ingress NetworkPolicy to `legacy-tools`.
- Hardened kube-apiserver, kube-controller-manager and kube-scheduler static pod manifests.
- Set static manifest permissions to `600`.
- Disabled profiling on all three control-plane components.
- Verified all three profiling flags are present once.
- Kubernetes API recovered and control-plane node remained Ready.

## 8.2 Security Reassessment

### kube-bench

- Baseline FAIL count: 8.
- After-hardening FAIL count: 5.
- Profiling checks 1.2.15, 1.3.2 and 1.4.1 changed from FAIL to PASS.

### Kubescape NSA

- Baseline compliance score: 75.30%.
- After-hardening compliance score: 76.89%.
- Improvement: 1.59 percentage points.
- Passed: 17 controls.
- Failed: 4 controls.
- Action required: 5 controls.
- Scan coverage: 83% (24 of 26 controls evaluated).
- Administrative Roles (C-0035) remains failed.
- Two controls require operator-only host data and were not evaluated.
- C-0035 remained failed in both baseline and after-hardening scans.

## Environment and Limitations

- Cluster: kind `cks-lab`, Kubernetes v1.35.8.
- CNI: kindnet; Calico was not installed.
- Kubescape reported missing operator CRDs and cloud-provider data. These limitations are reflected in its scan coverage.
