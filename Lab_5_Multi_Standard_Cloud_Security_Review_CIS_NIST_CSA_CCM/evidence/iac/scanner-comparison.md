# IaC Scanner Coverage Comparison

## Insecure Terraform Baseline

| Issue | Checkov ID | Trivy ID | KICS Query | CIS AWS | NIST 800-53 | CCM v4 |
|---|---|---|---|---|---|---|
| SSH open to 0.0.0.0/0 | CKV_AWS_24 | AVD-AWS-0107 | Security Group With Unrestricted Access To SSH | 5.2 | SC-7 | IVS-03 |
| RDS unencrypted | CKV_AWS_16 | AVD-AWS-0080 | DB Instance Storage Not Encrypted | 2.3.1 | SC-28 | CEK-03 |
| RDS publicly accessible | CKV_AWS_17 | AVD-AWS-0180 | RDS DB Instance Publicly Accessible | 2.3.3 | SC-7 | IVS-03 |
| EBS unencrypted | CKV_AWS_3 | AVD-AWS-0026 | EBS Volume Encryption Disabled | 2.2.1 | SC-28 | CEK-03 |
| IAM wildcard permissions | CKV_AWS_62, CKV_AWS_63 | AVD-AWS-0057 | IAM Policies With Full Privileges | 1.16 | AC-6 | IAM-05 |
| Hard-coded DB password | Not detected in Terraform framework | Not detected | Passwords And Secrets - Generic Password | n/a | IA-5 | IAM-14 |

## Scanner Results

- Checkov: 13 passed, 36 failed.
- Trivy: 3 Critical, 12 High, 4 Medium, 7 Low.
- KICS: 12 High, 4 Medium, 2 Low, 10 Info.

## Observations

- All three scanners provide different detection coverage.
- KICS identified the public SSH rule, public RDS, storage encryption issues and wildcard IAM permissions.
- KICS also reported the generic hard-coded password finding.
- Trivy reported 26 failed misconfigurations across severity levels.
- Checkov reported 36 failed checks, showing the value of using multiple IaC scanners.
- Scanner counts and severity classifications are not directly equivalent.
- This was an offline security assessment; no Terraform resources were deployed.
