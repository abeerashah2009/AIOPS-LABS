# Advanced Bash Automation for AIOps

## Project Overview

This project implements a modular Bash-based AIOps log anomaly detection system. It collects application logs from multiple sources, analyzes events, detects abnormal behaviour, and delivers reliable alerts through a webhook.

The project also includes automated testing and scheduled execution using systemd.

## Features

- Strict-mode Bash CLI and configuration management.
- Deterministic application log generation.
- Log normalization and minute-level aggregation.
- Statistical anomaly detection using z-scores.
- Error-spike and high-latency detection.
- File, systemd journal, and Docker log collection.
- Webhook alert delivery with retries and exponential backoff.
- Duplicate alert suppression.
- Persistent spool for failed alert delivery.
- Automated testing using bats-core.
- systemd timer scheduling and cron comparison.

## Project Structure

```text
.
├── bin/
│   ├── aiops-detect
│   └── gen-logs
├── data/
│   └── app.log
├── etc/
│   └── aiops.conf
├── evidence/
│   ├── task-1-verification.txt
│   ├── task-2-verification.txt
│   ├── task-3-verification.txt
│   ├── task-4-verification.txt
│   ├── task-5-verification.txt
│   ├── task-5-lint-verification.txt
│   ├── task-6-verification.txt
│   └── task-7-verification.txt
├── lib/
│   ├── alert.sh
│   ├── collect.sh
│   ├── common.sh
│   └── detect.sh
├── scratch/
├── state/
├── tests/
│   └── detect.bats
├── webhook/
│   └── receiver.py
├── NOTES.md
└── README.md
```

## Requirements

- Linux
- Bash
- Docker
- systemd
- Python 3
- curl
- jq
- ShellCheck
- bats-core
- flock

## Usage

Show command-line help:

```bash
bin/aiops-detect --help
```

Run detection against the sample log file:

```bash
bin/aiops-detect -s file -o tsv
```

Run detection against a Docker container:

```bash
bin/aiops-detect -s docker -c aiops-app -m 5 -o tsv
```

Generate deterministic sample logs:

```bash
bin/gen-logs
```

Run automated tests:

```bash
bats tests/detect.bats
```

## Detection Engine

The detection engine normalizes log events and aggregates them into minute-level buckets. It calculates error counts, average latency, and statistical z-scores.

It identifies anomalies through:

- Error spikes.
- High average latency.

### CLI Exit Codes

| Code | Description |
|---|---|
| 0 | No anomalies detected |
| 1 | Runtime or input error |
| 2 | Anomalies detected |
| 3 | Missing dependency |
| 64 | Invalid command-line usage |

## Multi-Source Collection

The collection module supports:

- Application log files.
- systemd journal events.
- Docker container logs.

Fault injection was used to test abnormal application behaviour and verify detection.

## Reliable Alerting

The alerting module provides:

- HTTP webhook delivery.
- Configurable retry attempts.
- Exponential backoff.
- Deterministic alert keys.
- Duplicate alert suppression.
- Persistent alert spooling during webhook outages.

The Python webhook receiver provides a local endpoint for testing delivery and recovery.

## Automated Testing

The project uses bats-core to test log normalization, aggregation, anomaly detection, alert key generation, retry behaviour, CLI validation, and output formats.

The final test suite passed all 11 tests after an intentional regression was detected and the original detection logic restored.

## Scheduling

A systemd one-shot service and timer were configured to execute the detector every two minutes.

A temporary cron comparison using `flock` was also tested to prevent overlapping executions. The temporary cron entry was removed after verification.

## Evidence and Documentation

The `evidence/` directory contains verification records for Tasks 1–7.

`NOTES.md` contains detailed annotated implementation notes, task results, and verification information.

## Security and Git Hygiene

Runtime state, alert spool data, sent-alert keys, credentials, private keys, certificates, virtual environments, caches, and temporary files should not be committed.

Review `.gitignore` and staged files before pushing the project to GitHub.

## Author

Abeera Shah
