# Task 8 — Multi-Standard Control Mapping and Analysis

## 1. Consolidated Assessment

The consolidated report collected **553 findings from 9 evidence sources** across host, container, Kubernetes and Infrastructure-as-Code layers.

| Theme | Pass | Fail | Status |
|---|---:|---:|---|
| Secrets management | 14 | 39 | Partial |
| Privileged access | 28 | 20 | Partial |
| Encryption | 16 | 4 | Partial |
| Network exposure | 20 | 9 | Partial |
| Logging and monitoring | 17 | 45 | Partial |
| Resilience | 12 | 3 | Partial |
| Vulnerability management | 2 | 6 | Partial |
| Secure configuration | 129 | 111 | Partial |
| Unmapped | 41 | 37 | Partial |

## 2. Highest Failure Theme and Layer

Secure configuration has the highest number of failures, with **111 failed findings**.

Failure distribution:

- Host: 90
- Kubernetes: 20
- Container: 1

The host layer contributes most secure-configuration failures. These results show that operating-system configuration and baseline hardening require further remediation and validation.

Logging and monitoring is another significant area, with 45 failures.

## 3. Unmapped Findings and Pattern Improvement

The initial mapping contained **88 unmapped findings**.

Ten sampled findings were reviewed. Their titles included process namespace isolation, streaming connection timeout, AUFS storage driver, user namespaces, USB storage controls, systemd journal upload, API server bind address and insecure port configuration.

New matching patterns were added to the secure-configuration, logging-monitoring and network-exposure themes.

After updating the mapping and rebuilding the report, unmapped findings decreased:

| Measurement | Count |
|---|---:|
| Before mapping improvement | 88 |
| After mapping improvement | 78 |
| Reduction | 10 |

Some findings remain unmapped because their control IDs and titles need additional context-specific mapping rules. They should not be forced into unrelated themes.

## 4. Meaning of Partial Status

A theme is marked Partial when it contains both passing and failing findings.

Passing controls demonstrate that some requirements are satisfied, but they do not cancel the remaining failures. A theme should only be marked Compliant when all evaluated findings pass and there are no outstanding failures.

## 5. Why Per-Control Evidence Matters

Auditors need traceable evidence for individual controls rather than relying on one overall compliance score.

Per-control evidence provides:

- Exact control identifiers and descriptions.
- The evidence source and affected security layer.
- Individual pass or fail status.
- Reproducible test results.
- Clear remediation ownership and risk acceptance records.
- Visibility into exceptions and residual risks.

A single score can hide critical failures, incomplete coverage and differences in control severity.

## 6. Assessment Limitations

The kube-bench assessment used a fallback execution path that assumed Kubernetes version 1.18 because automatic version detection was unavailable. Its results are preliminary and must not be represented as a validated CIS Kubernetes v1.35.8 benchmark.

The assessment also includes accepted lab deviations and residual findings documented in the risk register. No Terraform infrastructure was deployed to a real AWS account; Terraform results are based on validation and plan analysis.

## 7. Conclusion

The consolidated assessment provides a cross-layer view of security controls mapped to CIS, NIST SP 800-53 Rev. 5 and CSA CCM v4.

The highest priority for further review is host secure configuration, followed by logging and monitoring and secrets management. Remaining unmapped findings require further classification before the report can be treated as complete control coverage.
