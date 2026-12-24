# MedLedger — Defense-in-Depth Security Architecture

## Project Overview

This project designs, implements and validates a defense-in-depth security architecture for a fictional healthcare records platform called **MedLedger**.

The implementation combines threat modeling, internal Public Key Infrastructure (PKI), network segmentation, identity and access management, policy-based authorization, deployment guardrails, vulnerability scanning and host security assessment.

The objective is to demonstrate how multiple security layers work together to protect sensitive application data and restrict unauthorized access.

## Architecture

The application uses a segmented three-tier design:

| Security zone | Component | Responsibility |
|---|---|---|
| DMZ | Nginx reverse proxy | TLS termination, request filtering and mTLS administration |
| Application | Python Records API | Application logic and records access |
| Data | PostgreSQL | Persistent application data |
| IAM | Keycloak | Authentication, users and roles |
| Authorization | Open Policy Agent | JWT verification and access decisions |
| PKI | Step CA | Internal certificate issuance |

The database is not published to the host. Application and data networks are isolated Docker networks. Management services are restricted to loopback access.

The host already uses port 8443, so the proxy is published on `127.0.0.1:9443` and listens on port 8443 inside its container.

## Security Implementation

### 1. Threat Modeling

- Built a pytm-based architecture and threat model.
- Defined actors, components, data flows and trust boundaries.
- Generated a Data Flow Diagram and threat report.
- Created a control traceability matrix.

Artifacts: `threatmodel/`, `reports/dfd.svg`, `reports/threats.csv`, `docs/control-matrix.md`.

### 2. Internal PKI

- Deployed Step CA.
- Created a root and intermediate CA hierarchy.
- Issued a TLS server certificate for the reverse proxy.
- Issued an administrative client certificate.
- Verified certificate chains with OpenSSL.
- Restricted private-key permissions.

Evidence: `evidence/task-2-internal-pki.txt`.

### 3. Segmented Application Stack

- Deployed Nginx, the Python Records API and PostgreSQL.
- Separated DMZ, application and data networks.
- Enabled TLS 1.2/1.3 and security headers.
- Protected the administrative endpoint with mutual TLS.
- Restricted database access to the application tier.
- Applied host nftables egress filtering.

Validation confirmed successful API and database health checks, successful authorized mTLS access, rejection without a client certificate, and blocked unauthorized network paths.

Evidence: `evidence/task-3-segmented-stack.txt`.

### 4. Identity and Access Management

Configured Keycloak with:

- MedLedger realm.
- Clinician and auditor roles.
- Separate test users.
- Password complexity requirements.
- Brute-force protection and account lockout.
- Short-lived access tokens and API audience configuration.

Evidence: `evidence/task-4-keycloak-iam.txt`.

### 5. Policy-Based Authorization

Implemented OPA Rego authorization using Keycloak JWTs.

The policy verifies token signature, issuer, audience, expiry, role claims, HTTP method and requested resource.

**Validation result: 10/10 authorization cases passed**, including valid role access, denied operations, missing tokens and forged signatures.

Evidence: `evidence/task-5-opa-authorization.txt`.

### 6. Policy-as-Code Guardrails

Created Conftest policies for Docker Compose and Dockerfiles.

The policies check privileged mode, Linux capabilities, non-root execution, image tags, published port bindings, password handling, read-only filesystems and privilege escalation settings.

Validation results:

- Compose policy: 9/9 passed.
- Dockerfile policy: 3/3 passed.
- Insecure fixture: seven policy failures detected.

The proxy, API and database were hardened with read-only root filesystems, dropped capabilities and `no-new-privileges`.

Evidence: `evidence/task-6-conftest-guardrails.txt`.

### 7. Vulnerability and Configuration Assessment

**Trivy**

- Records API: zero HIGH/CRITICAL findings; release gate passed.
- Nginx image: 78 HIGH/CRITICAL findings recorded.
- PostgreSQL image: 33 HIGH/CRITICAL findings recorded.
- Added an application Dockerfile health check and reran the configuration scan.

**Docker Bench Security**

- Version: v1.6.0.
- Total warnings: 49.
- Findings include writable root filesystems on OPA, Keycloak and Step CA, missing resource restrictions and other runtime hardening recommendations.

**Lynis**

- Host hardening index: 59.
- Recommendations include reviewing host security packages and updating the audit tool.

Detailed reports are retained in `reports/`, with task summaries in `evidence/`.

## Repository Structure

```text
.
├── app/                 # Records API and Dockerfile
├── docs/                # Control matrix and annotated notes
├── evidence/            # Task-by-task validation evidence
├── policies/            # OPA authorization policy
├── policy/              # Conftest policies and test fixture
├── proxy/               # Nginx configuration
├── reports/             # Threat, vulnerability and audit reports
├── threatmodel/         # Threat model source and analysis
├── tls/                 # Public certificates and local private keys
├── secrets/             # Local-only credentials and environment files
├── tools/               # Docker Bench Security source
├── docker-compose.yml
├── versions.env
├── versions.lock
├── authz_matrix.sh
├── get_token.sh
└── jwt_claims.sh
```

Private keys, credentials, secret environment files and local virtual environments must not be committed.

## Validation Summary

| Area | Result |
|---|---|
| Threat model | Generated DFD and threat report |
| Internal PKI | Certificate chains verified |
| TLS and mTLS | Validated |
| Network segmentation | Unauthorized paths blocked |
| Keycloak IAM | Roles and brute-force protection tested |
| OPA authorization | 10/10 cases passed |
| Conftest Compose policy | 9/9 passed |
| Conftest Dockerfile policy | 3/3 passed |
| Trivy API release gate | Passed; zero HIGH/CRITICAL findings |
| Docker Bench | 49 warnings documented |
| Lynis | Hardening index 59 |

## Residual Risks and Further Hardening

This lab is a security demonstration, not a production certification. The following work remains:

1. Enable database encryption at rest.
2. Configure TLS for API-to-database communication.
3. Review and remediate Nginx and PostgreSQL vulnerability findings.
4. Harden OPA, Keycloak and Step CA container filesystems.
5. Add appropriate CPU, memory and PID restrictions.
6. Add health checks for supporting services.
7. Persist nftables egress filtering across host reboots.
8. Review outstanding Docker Bench and Lynis recommendations.

Compensating controls include isolated Docker networks, an unpublished database port, restricted management listeners, least-privilege database access, proxy TLS, administrative mTLS and role-based authorization.

## Technical Notes

- Environment: Ubuntu 24.04.5.
- Python: 3.12.
- Docker Engine: 29.9.0.
- Keycloak: 24.0.5.
- OPA: 0.65.0.
- Conftest: 0.53.0.
- Step CA image: 0.26.1.

See `docs/annotated-lab-notes.md` for detailed implementation notes and `docs/control-matrix.md` for threat-to-control traceability.
