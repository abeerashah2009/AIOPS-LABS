# MedLedger Control Traceability Matrix

| # | Threat (STRIDE) | Affected element | Control (defense layer) | Implemented in | Evidence command |
|---|---|---|---|---|---|
| 1 | Information disclosure: sniffing on client flow (I) | HTTPS records request | TLS 1.2/1.3 with internal PKI | Task 2-3 | openssl s_client ... |
| 2 | Spoofing of admin identity (S) | mTLS admin request | Mutual TLS client certificates | Task 3 | curl --cert ... /admin/ |
| 3 | Lateral movement DMZ -> DB (E) | PostgreSQL | Network segmentation, internal networks | Task 3 | nc from proxy to DB fails |
| 4 | Data exfiltration from DMZ (I) | Reverse Proxy nginx | Egress filtering (nftables table medledger) | Task 3 | nc 1.1.1.1 from DMZ fails |
| 5 | Credential stuffing / brute force (S) | Keycloak IdP | Password policy, brute-force lockout | Task 4 | Password policy enforced; failed login attempts triggered account lockout; attack-detection API confirmed disabled=true; lockout cleared and login restored. |
| 6 | Elevation of privilege via role abuse (E) | Records API | OPA RBAC with verified JWT | Task 4–5 | OPA verifies Keycloak JWKS signature, issuer, audience and expiry; clinician records access and auditor-only audit access tested; 10/10 authorization cases passed. |
| 7 | Tampering with deployment config (T) | All containers | Conftest guardrails, cap_drop, no-new-privileges | Task 6 | Compose and Dockerfile Conftest policies passed; seven insecure fixture violations detected; proxy, app and DB hardened with read-only root filesystems, dropped capabilities, and no-new-privileges. |
| 8 | Known vulnerable components (E) | Container images and host | Trivy, Docker Bench, Lynis | Task 7 | Records API Trivy gate passed with 0 HIGH/CRITICAL findings; Nginx and PostgreSQL findings recorded in JSON reports; Docker Bench reported 49 warnings; Lynis hardening index was 59. |
| 9 | Data exposure and incomplete host hardening (I) | PostgreSQL, host and supporting services | Residual risk accepted for this lab: database volume encryption and API-to-DB TLS are not implemented; Docker Bench identified writable root filesystems on OPA, Keycloak and step-ca. DMZ nftables egress filtering is runtime-only and needs persistence. Compensating controls include isolated Docker networks, no published database port, least-privilege DB access, and loopback-only management services. Production deployment requires encrypted storage, DB TLS, read-only supporting containers and persistent firewall rules. |
