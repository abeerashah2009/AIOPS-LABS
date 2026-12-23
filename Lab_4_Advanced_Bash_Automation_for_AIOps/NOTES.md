# AIOps Advanced Bash Automation — Annotated Lab Notes

## Project Overview

This project implements a Bash-based AIOps log anomaly detection system.
It collects application events from multiple sources, normalizes and
aggregates the data, detects anomalous behaviour, sends webhook alerts,
and supports scheduled execution through systemd and cron.

The implementation uses modular Bash scripts, JSON processing, Docker,
systemd, Python for the webhook receiver, and bats-core for automated tests.

---

## Task 1 — Strict Mode, CLI, Configuration and ShellCheck

### Implementation
- Created `bin/aiops-detect` as the main executable.
- Created `lib/common.sh` for shared logging and helper functions.
- Created `etc/aiops.conf` for configurable detection and alert settings.
- Added strict Bash execution and command-line argument validation.
- Added configuration loading and meaningful error handling.

### Important configuration
- Log source: file
- Docker container: `aiops-app`
- Journal tag: `aiops-demo`
- Z-score threshold: 2.5
- Minimum errors: 3
- Latency threshold: 500 ms
- Output format: JSON
- Webhook endpoint: localhost port 8080
- Alert retries: 3

### Verification
- Bash syntax checks passed.
- ShellCheck passed.
- Invalid numeric values and unknown options returned exit code 64.
- Missing option arguments returned exit code 64.
- The incomplete early-stage CLI returned exit code 1 as expected.

---

## Task 2 — Deterministic Log Generation and Data Exploration

### Implementation
- Created `bin/gen-logs`.
- Generated the application dataset at `data/app.log`.
- Used deterministic log generation to make testing repeatable.
- Explored log levels, services, timestamps, and latency values with
  standard command-line tools.

### Dataset observations
- Total lines: 1,202.
- Valid application events: 1,200.
- Malformed lines: 2.
- ERROR events: 87.
- Services represented: payment, checkout, and inventory.
- The generated dataset contains three incident minutes.

### Verification note
The exploratory latency-summary command recorded an awk formatting
warning in the original evidence. The subsequent Task 3 aggregation
independently verified the correct latency measurements:
- Incident average latency: 973.5 ms.
- Normal average latency: 73.5 ms.

ShellCheck passed and deterministic generation was verified.

---

## Task 3 — Detection Engine

### Implementation
Created `lib/detect.sh` with the following functions:

1. `normalize_logs`
   - Normalizes event lines.
   - Removes malformed records.
   - Sorts valid timestamped events.

2. `aggregate_minutes`
   - Groups events into minute-level buckets.
   - Calculates error count, total count, and average latency.

3. `detect_anomalies`
   - Calculates baseline mean and standard deviation.
   - Computes z-scores.
   - Detects error spikes and high latency.

4. `anomalies_to_json`
   - Converts detected anomalies into JSON.
   - Returns an empty JSON array when no anomalies exist.

### Verification results
- Normalized events: 1,200.
- Minute buckets: 60.
- Detected anomaly minutes: 3.
- Incident timestamps: 10:30, 10:31, and 10:32.
- Incident error count: 10 per minute.
- Incident average latency: 973.5 ms.
- Incident z-score: 4.36.
- Detection reasons: `error_spike,high_latency`.

A flat baseline with standard deviation zero was handled safely.
A higher z-score threshold of 5 left the latency rule active.
JSON output and empty-input handling were verified.

ShellCheck passed.

---

## Task 4 — Multi-Source Collection

### Implementation
Created `lib/collect.sh` to support:
- File-based log collection.
- systemd journal collection.
- Docker container log collection.

Created `scratch/inject-fault.sh` to simulate application faults.

### Verification results

**File source**
- Collected 1,200 events.
- Detected three anomalous minutes.
- Returned exit code 2.

**Journal source**
- Collected five test events.
- Detected high latency.
- Returned exit code 2.

**Healthy Docker source**
- Collected normal application events.
- Detected no anomalies.
- Returned exit code 0.

**Docker fault injection**
- Injected a simulated fault for 65 seconds.
- Collected 72 events.
- Detected two anomalous minute buckets.
- Returned exit code 2.

**Error handling**
- Missing log file returned exit code 1.
- Missing Docker container returned exit code 1.
- Fault-injection cleanup removed its temporary marker.

Final source checks and lint passed.

---

## Task 5 — Reliable Alerting

### Implementation
Created `webhook/receiver.py` as a local HTTP webhook receiver.
Created `lib/alert.sh` for alert delivery and reliability.

Implemented:
- Deterministic alert keys using SHA-256.
- Duplicate alert suppression.
- HTTP webhook delivery.
- Retry handling with exponential backoff.
- Failure spooling to `state/spool.jsonl`.
- Persistent sent-alert tracking in `state/sent.keys`.
- Logging through the system logger.

### Verification results

**Initial delivery**
- Three alerts delivered.
- Three alert keys recorded.
- Three webhook records created.

**Duplicate suppression**
- Repeated alerts were suppressed.
- No additional webhook records were created.

**Simulated webhook outage**
- Webhook returned HTTP 503.
- Delivery retries were attempted.
- Three failed alerts were written to the spool.

**Recovery**
- Webhook recovered.
- Three alerts were delivered successfully.
- Webhook records increased to six.
- Sent keys remained three unique keys.

### Lint clarification
An initial mixed-file ShellCheck command included the Python receiver
and produced SC1071 because ShellCheck does not lint Python.
The separate final verification passed:
- ShellCheck: 0
- Bash syntax: 0
- Python syntax: 0

Runtime state files are generated data and should not be committed.

---

## Task 6 — Automated Testing with bats-core

### Implementation
Created `tests/detect.bats`.

The test suite covers:
- Log normalization.
- Minute aggregation.
- Anomaly detection.
- Zero-standard-deviation handling.
- Z-score threshold behaviour.
- Deterministic alert keys.
- Retry limits.
- CLI argument validation.
- JSON output.
- Unreadable input handling.
- TSV output.

### Verification results
- Total tests: 11.
- Final passing tests: 11.
- Final failures: 0.
- Bash syntax: passed.
- ShellCheck: passed.

### Regression testing
An intentional detection-condition mutation was introduced to
demonstrate that the test suite detects incorrect behaviour.
The regression was detected by the tests.

The original detection condition was restored.
The complete test suite was rerun successfully with 11 passing tests.

---

## Task 7 — systemd Timer and Cron Scheduling

### Implementation
Created the systemd service:
`/etc/systemd/system/aiops-detect.service`

Created the systemd timer:
`/etc/systemd/system/aiops-detect.timer`

The service runs the detector against the `aiops-app` Docker container.
The timer is configured to run every two minutes.

A temporary cron comparison was also configured using `flock` to
prevent overlapping executions. The temporary cron entry was removed
after verification.

### Verification results
- systemd unit validation: passed.
- Timer enabled: yes.
- Timer active: yes.
- Docker container: running.
- Fault injection: completed successfully.
- Service result: success.
- Detector exit status: 2, indicating anomalies detected.
- Two Docker anomaly alerts delivered.
- Duplicate suppression verified on the second run.
- Temporary cron entry removed.
- Final journal check confirmed Docker detector runs.

The service's `SuccessExitStatus=2` allows the systemd one-shot
service to treat the detector's documented anomaly exit code as
a successful service execution.

---

## Final Project Structure

Main project components:

- `bin/aiops-detect` — main detector CLI.
- `bin/gen-logs` — deterministic log generator.
- `lib/common.sh` — shared Bash helpers.
- `lib/detect.sh` — detection and aggregation logic.
- `lib/collect.sh` — multi-source log collection.
- `lib/alert.sh` — reliable alert delivery.
- `etc/aiops.conf` — detector configuration.
- `data/app.log` — generated test dataset.
- `webhook/receiver.py` — webhook receiver.
- `tests/detect.bats` — automated tests.
- `scratch/` — development and fault-injection scripts.
- `evidence/` — task verification records.
- `state/` — runtime alert state and spool data.

## Final Verification Summary

| Task | Main verification |
|---|---|
| 1 | CLI, configuration, Bash syntax and ShellCheck |
| 2 | Deterministic dataset and log exploration |
| 3 | Normalization, aggregation and anomaly detection |
| 4 | File, journal and Docker collection |
| 5 | Webhook delivery, retries, deduplication and spool |
| 6 | 11 bats tests passing after regression restoration |
| 7 | systemd timer, service execution and cron comparison |

## Git and Security Notes

Before committing:
- Exclude virtual environments and Python caches.
- Exclude runtime state, sent-alert keys, spool files and logs.
- Exclude generated temporary files and unnecessary artifacts.
- Exclude credentials, tokens, private keys and certificates.
- Stage only the relevant lab directory.
- Review staged file names and sizes.
- Run `git diff --cached --check`.
- Verify the final commit is pushed to the intended GitHub branch.
