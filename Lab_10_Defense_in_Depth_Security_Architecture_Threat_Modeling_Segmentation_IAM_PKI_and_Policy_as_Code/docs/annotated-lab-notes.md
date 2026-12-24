# MedLedger Defense-in-Depth Lab — Annotated Technical Notes

## Project purpose

This project designs and validates a layered security architecture for a fictional MedLedger healthcare-records platform. It applies threat modeling, internal PKI, network segmentation, identity and access management, authorization, policy-as-code, vulnerability scanning, and host/container security assessment.

The lab demonstrates practical security controls and records both successful validations and remaining risks.

## Architecture and network design

The platform uses three network zones:

- **DMZ:** Reverse proxy entry point.
- **Application zone:** Records API.
- **Data zone:** PostgreSQL database.

The design also includes supporting security services:

- Step CA for internal certificate issuance.
- Keycloak for identity and role management.
- Open Policy Agent (OPA) for authorization decisions.
- Conftest for deployment policy validation.

The reverse proxy is the only application entry point published to the host. The database has no published host port. Keycloak, OPA and Step CA management endpoints are bound to loopback.

The host already uses port 8443 for its DCV service, so the MedLedger proxy is exposed on host port 9443 and listens on container port 8443.

## Task 1 — Threat modeling and control mapping

Created a pytm-based threat model describing the MedLedger actors, components, data flows and trust boundaries.

Key artifacts:

- `threatmodel/tm_medledger.py`
- `threatmodel/analyze.py`
- `reports/dfd.svg`
- `reports/threats.csv`
- `docs/control-matrix.md`
- `evidence/task-1-threat-model.txt`

The generated model reported 210 findings across multiple severity levels. The control matrix maps identified threats to implemented security controls and their evidence.

Residual design concerns include API input sanitization and database encryption at rest. These are recorded rather than represented as completed controls.

## Task 2 — Internal PKI

Deployed an internal Step CA service and generated certificates for the reverse proxy and administrative client.

Implemented:

- Root and intermediate CA hierarchy.
- Proxy server certificate with appropriate SANs.
- Administrative client certificate for mutual TLS.
- Certificate-chain verification using OpenSSL.
- Restricted permissions on private key files.
- Loopback-only CA service exposure.

Evidence:

- `evidence/task-2-internal-pki.txt`

Private CA signing material and passwords remain outside the Git-tracked project artifacts. Private leaf keys must also remain excluded from Git.

## Task 3 — Segmented three-tier application

Built a containerized application consisting of:

- Nginx reverse proxy.
- Python Records API.
- PostgreSQL database.

Implemented separate Docker networks for the DMZ, application and data tiers. The application and data networks are internal. The proxy provides TLS termination, security headers and a protected administrative endpoint requiring a valid client certificate.

Validation demonstrated:

- Proxy health endpoint responds successfully.
- Records API can reach PostgreSQL.
- Proxy can reach the API.
- Proxy and DMZ cannot directly reach the database.
- DMZ outbound traffic is filtered by a host nftables rule.
- Administrative mTLS succeeds with the client certificate and is denied without it.

The nftables egress rule is runtime-only and must be made persistent before production deployment.

Evidence:

- `evidence/task-3-segmented-stack.txt`

## Task 4 — Keycloak identity and access management

Deployed Keycloak and configured the MedLedger realm.

Implemented:

- Clinician and auditor roles.
- Separate test users with different role assignments.
- Password policy requirements.
- Brute-force protection and account lockout.
- Short-lived access tokens.
- Audience configuration for the Records API.

Validated role claims and account lockout behavior. The lockout test account was restored after testing.

Evidence:

- `evidence/task-4-keycloak-iam.txt`

Credentials and environment secrets are stored locally and must not be committed.

## Task 5 — Open Policy Agent authorization

Implemented Rego authorization policy for MedLedger API access.

The policy validates Keycloak-issued JWTs using the realm JWKS and checks:

- Token signature.
- Issuer.
- Audience.
- Expiry.
- Role claims.
- HTTP method and requested path.

Authorization tests covered clinician, auditor, unprivileged user, invalid token and missing-token scenarios.

Result: 10 of 10 authorization cases passed.

Evidence and implementation:

- `policies/authz.rego`
- `authz_matrix.sh`
- `evidence/task-5-opa-authorization.txt`

## Task 6 — Conftest policy-as-code

Created deployment policies for Docker Compose and Dockerfiles.

The policies check controls such as:

- No privileged containers.
- Dropped Linux capabilities.
- `no-new-privileges`.
- Explicit image tags.
- Loopback-only published ports.
- No plaintext password environment variables.
- Non-root Dockerfile execution.
- Read-only root filesystems.

The intentionally insecure fixture demonstrated policy detection. The hardened Compose and Dockerfile checks passed.

All three application containers were validated with read-only root filesystems, dropped capabilities and `no-new-privileges`.

Evidence and implementation:

- `policy/compose.rego`
- `policy/dockerfile.rego`
- `policy/bad-compose.yml`
- `evidence/task-6-conftest-guardrails.txt`

## Task 7 — Vulnerability and configuration assessment

### Trivy

Scanned the Records API, Nginx and PostgreSQL images.

- Records API: zero HIGH/CRITICAL findings; release-gate exit code 0.
- Nginx: 78 HIGH/CRITICAL findings recorded.
- PostgreSQL: 33 HIGH/CRITICAL findings recorded.
- Added a Dockerfile health check to the Records API.
- Rebuilt and revalidated the application after the change.

Reports:

- `reports/trivy-medledger_records-api_1.0.json`
- `reports/trivy-nginxinc_nginx-unprivileged_1.27-alpine.json`
- `reports/trivy-postgres_16-alpine.json`

The Nginx and PostgreSQL findings require review and remediation before production use.

### Docker Bench Security

Executed Docker Bench Security v1.6.0.

The report recorded 49 warnings. Notable findings include:

- OPA, Keycloak and Step CA use writable root filesystems.
- Supporting containers lack some resource restrictions and health checks.
- Additional privilege, restart-policy and PID-limit recommendations remain.

These findings are documented as hardening gaps. They were not changed blindly because the lab services were already operational and the host has limited resources.

Evidence:

- `reports/docker-bench.txt`
- `evidence/task-7-2-docker-bench.txt`

### Lynis

Executed a host security audit.

- Hardening index: 59.
- Recommendations included updating Lynis and reviewing additional host packages and protections such as `fail2ban`.

Evidence:

- `reports/lynis.txt`
- `evidence/task-7-3-lynis.txt`

## Residual risks and production recommendations

The following items remain open for further hardening:

1. Enable encryption at rest for database storage.
2. Configure TLS for API-to-database communication.
3. Review and remediate outstanding Nginx and PostgreSQL vulnerabilities.
4. Use read-only root filesystems for OPA, Keycloak and Step CA where compatible.
5. Add appropriate CPU, memory and PID limits to supporting containers.
6. Add runtime health checks for supporting services.
7. Persist the host nftables egress rule across reboots.
8. Review Docker Bench and Lynis recommendations before production deployment.

Compensating controls include isolated Docker networks, an unpublished database port, restricted management listeners, least-privilege database access, TLS at the proxy, mTLS for administrative access and role-based authorization.

## Evidence and repository hygiene

Task evidence is stored under `evidence/`. Assessment reports are stored under `reports/`.

Do not commit:

- `.venv/` or Python cache files.
- Private keys or CA signing material.
- Passwords, tokens or secret environment files.
- Local caches and unnecessary generated artifacts.

Public certificates and non-secret technical evidence may be retained where appropriate.

## Overall result

The lab demonstrates a layered security implementation from architecture and trust boundaries through runtime enforcement and security assessment. Each task has supporting evidence. Remaining findings and limitations are explicitly documented so the project does not overstate its security posture.
