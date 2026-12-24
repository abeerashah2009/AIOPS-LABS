# Lab 11 — Annotated Technical Notes

## Task 1 — Mock Jira API
FastAPI mock service supporting authentication, server information, issue creation and retrieval, search, pagination, transitions, comments, updates, seed/reset, and Jira field metadata. Verified version 9.12.0 and HTTP 401 for unauthenticated requests.

## Task 2 — REST Client
Implemented authenticated Python requests, timeouts, issue operations, pagination, transitions, and HTTP error handling.

## Task 3 — Jira Lifecycle
Used the Jira Python library to create and update an incident, inspect transitions, add comments and labels, and resolve the issue with resolution Done.

## Task 4 — Alert Automation
Processed alert JSON, created tickets, added comments, resolved incidents, and skipped duplicates. First run: 3 created, 1 commented, 1 resolved, 2 skipped. Repeat run verified deduplication.

## Task 5 — Resilience
WireMock simulated HTTP 503, HTTP 429, successful recovery, slow responses, and persistent failure. Implemented bounded retries, backoff, and timeouts.

## Task 6 — Automated Tests
Pytest covered REST client, resilience, and alert processing. A deliberate pagination defect was caught and corrected. Final result: 12 passed.

## Task 7 — SLA Reporting
Priority targets: Highest 4h, High 8h, Medium 24h, Low 72h. Implemented MTTR calculations, breach counts, open incidents by service, and stale incident escalation using the `sla-breached` label.

### Verified Results
| Priority | Resolved | MTTR | SLA | Breaches |
|---|---:|---:|---:|---:|
| Highest | 8 | 4.62h | 4h | 5 |
| High | 8 | 7.62h | 8h | 2 |
| Medium | 8 | 21.75h | 24h | 0 |
| Low | 8 | 62.62h | 72h | 0 |

25/32 resolved incidents met SLA (78.1%). Eight stale incidents escalated: OPS-1, OPS-6, OPS-11, OPS-16, OPS-21, OPS-26, OPS-31, OPS-36. Second run escalated zero, confirming idempotency.

## Security
Keep `.env`, `.venv`, credentials, private keys, logs, PID files, and caches out of Git. Review staged files before committing.
