# Acme Payments Risk Acceptance Register

| ID | Check | Resource | Justification | Compensating control | Owner | Review date |
|---|---|---|---|---|---|---|
| RISK-001 | Docker no-new-privileges global deviation | Docker host | Global setting conflicts with Kind Kubernetes node requirements | Apply no-new-privileges to application containers individually | Platform Security | 2027-01-24 |
| RISK-002 | net.ipv4.ip_forward | Ubuntu host | Required for Docker and Kubernetes networking | Host firewall and Kubernetes NetworkPolicies | Platform Security | 2027-01-24 |
| RISK-004 | CKV_AWS_144 | S3 logs bucket | Cross-region replication not required for lab log data | Encryption, versioning and public access blocking | CISO | 2027-01-24 |
| RISK-005 | CKV2_AWS_62 | S3 logs bucket | Event notifications not required for lab log data | Encryption, versioning and restricted bucket access | CISO | 2027-01-24 |
| RISK-007 | CKV_AWS_353 - RDS Performance Insights | Payments RDS | Performance Insights remains disabled; retain as a tracked residual finding | Private RDS, encryption, backups and restricted security group | Cloud Platform | 2027-01-24 |
| RISK-008 | CKV_AWS_118 - RDS Enhanced Monitoring | Payments RDS | Enhanced Monitoring remains disabled; review monitoring requirements | CloudWatch service-level monitoring and database access restrictions | Cloud Platform | 2027-01-24 |
| RISK-009 | CKV2_AWS_30 - PostgreSQL Query Logging | Payments RDS | Query logging configuration remains a follow-up item | Private network access, encryption and restricted database access | Cloud Platform | 2027-01-24 |
| RISK-010 | CKV2_AWS_64 - KMS key policy | KMS data key | Explicit customer-managed key policy remains to be defined and reviewed | Key rotation enabled and access restricted through IAM | Cloud Security | 2027-01-24 |
| RISK-011 | CKV2_AWS_61 - S3 lifecycle configuration | S3 logs bucket | Lifecycle retention and expiration rules remain to be configured | S3 versioning and encryption enabled | Cloud Platform | 2027-01-24 |
| RISK-012 | CKV_AWS_18 - S3 access logging | S3 logs bucket | Server access logging remains a follow-up item | Public access blocked; bucket encryption and versioning enabled | Cloud Platform | 2027-01-24 |
