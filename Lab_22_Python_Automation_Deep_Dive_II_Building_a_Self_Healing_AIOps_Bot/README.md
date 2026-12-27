# Python Automation Deep Dive II: Building a Self-Healing AIOps Bot

## Overview
A Python-based self-healing AIOps bot that monitors microservices, detects failures and anomalies, performs guarded Docker remediation, verifies recovery, and generates JSON reports.

## Architecture
- Three Orders service replicas
- Docker-based fleet and Prometheus monitoring
- Python 3.12 and Typer CLI
- Pydantic configuration validation
- Async health checks with retries
- Prometheus metrics and pandas analysis
- Statistical anomaly detection
- Guarded Docker remediation
- End-to-end automated pipeline
- systemd service and two-minute timer

## Main Features
- Structured JSON logging
- Concurrent service health monitoring
- Prometheus metrics collection
- Rolling z-score anomaly detection
- Dry-run and execute remediation modes
- Service allowlist and restart cooldown
- Restart budget protection
- Post-restart health verification
- Graceful degradation during Prometheus outages
- Automated JSON reports

## Project Structure
- config.yaml
- pyproject.toml
- src/aiops_bot/
- tests/
- evidence/
- reports/ (runtime output)
- state/ (runtime state)
- validate_lab.sh
- README.md

## Setup
Activate the virtual environment:

    source .venv/bin/activate

Validate configuration:

    aiops-bot validate-config

## Usage

Health checks:

    aiops-bot health

Metrics:

    aiops-bot metrics --json

Run in dry-run mode:

    aiops-bot run

Execute remediation:

    aiops-bot run --execute

Run unit tests:

    python -m pytest -q

Run full validation:

    ./validate_lab.sh

## systemd Automation

Check timer:

    systemctl status aiops-bot.timer

List scheduled executions:

    systemctl list-timers aiops-bot.timer

Run service manually:

    sudo systemctl start aiops-bot.service

View logs:

    sudo journalctl -u aiops-bot.service -f

## Safety and Reliability
- Dry-run before execution
- Allowlisted services only
- Restart cooldown and budget controls
- Docker error handling
- Health verification after remediation
- Graceful Prometheus failure handling

## Validation Results
- 13 validation checks passed
- 0 validation failures
- 24 automated tests passed
- Pipeline compilation passed
- Prometheus graceful degradation verified
- Docker recovery verified
- systemd scheduled recovery verified

## Evidence
Task execution evidence is available in the evidence directory.

## Author
AIOps / Python Automation Project
