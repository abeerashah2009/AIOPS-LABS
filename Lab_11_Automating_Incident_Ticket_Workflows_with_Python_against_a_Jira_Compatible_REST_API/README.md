# Lab 11 — Jira Incident Automation

## Overview
Python-based Jira-compatible incident automation, alert processing, API resilience, automated testing, and SLA reporting.

## Technology
- Ubuntu 24.04.5 and Python 3.12
- FastAPI, Uvicorn, requests, Jira Python library
- pandas, pytest, responses
- WireMock and Docker

## Completed Tasks
1. Mock Jira REST API
2. Python REST client
3. Jira issue lifecycle automation
4. Alert automation and deduplication
5. HTTP retries and timeout testing
6. Automated pytest suite
7. MTTR reporting and SLA escalation

## SLA Results
| Priority | SLA | Mean MTTR | Breaches |
|---|---:|---:|---:|
| Highest | 4h | 4.62h | 5 |
| High | 8h | 7.62h | 2 |
| Medium | 24h | 21.75h | 0 |
| Low | 72h | 62.62h | 0 |

Resolved within SLA: 25/32 (78.1%). Eight stale incidents escalated. Repeat run: zero duplicate escalations.

## Project Directories
- mockjira/ — mock API
- tests/ — automated tests
- data/ — alert inputs
- solutions/ — task solutions
- wiremock/ — HTTP mappings
- reports/ — CSV reports
- evidence/ — validation evidence
- docs/ — annotated notes

## Validation
Run `pytest -q` and `./check_lab.sh` after starting the mock Jira and WireMock services.

Final result: 12 pytest tests passed; 12 lab validation checks passed.

## Security
Never commit `.env`, `.venv`, tokens, private keys, logs, PID files, or caches.
