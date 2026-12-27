# Lab 25 - Python Selenium II

## Project Overview
This project implements resilient browser automation and synthetic monitoring for an Operations Dashboard using Python, Selenium, pytest, Docker and Selenium Grid.

## Tasks Completed

### Task 1 - Environment Setup
- Deployed Flask OpsBoard application.
- Configured Docker Compose services.
- Started Selenium Grid with Chrome and Firefox nodes.

### Task 2 - Remote Browser Automation
- Configured remote WebDriver.
- Tested Chrome and Firefox connectivity.
- Implemented browser screenshots and troubleshooting.

### Task 3 - Wait Strategies
- Implemented reusable explicit wait helpers.
- Compared naive, implicit and explicit waits.
- Added unit tests for wait utilities.

### Task 4 - Page Object Model
- Created reusable page classes.
- Implemented login and dashboard automation.
- Added pytest fixtures and failure evidence capture.

### Task 5 - Advanced Interactions
- Automated dialogs, frames, windows and hover actions.
- Tested JavaScript interactions.
- Reproduced and resolved stale-element issues.

### Task 6 - Incident Form Automation
- Implemented CSV-driven test cases.
- Automated incident creation and validation.
- Tested file uploads and API verification.
- Compared normal login with cookie-based login.

### Task 7 - Cross-Browser Execution
- Executed Chrome and Firefox test suites.
- Tested parallel execution with pytest-xdist.
- Generated JUnit reports.
- Verified failure screenshots and HTML artifacts.

### Task 8 - Synthetic Monitoring and SLOs
- Implemented SLO evaluation and unit tests.
- Created a synthetic browser journey monitor.
- Recorded monitoring history in JSONL.
- Exported Prometheus textfile metrics.
- Tested latency breaches, timeout failures and recovery.
- Verified monitoring with Chrome and Firefox.

## Technologies Used
- Python
- Selenium WebDriver
- pytest
- pytest-xdist
- Flask
- Docker and Docker Compose
- Selenium Grid
- Chrome and Firefox
- Prometheus metrics

## Project Structure
- `app/` - OpsBoard Flask application
- `framework/` - WebDriver, waits and page objects
- `tests/` - Browser and unit tests
- `scripts/` - Smoke tests, monitoring and reporting
- `data/` - Incident test data
- `evidence/` - Task verification records
- `artifacts/` - Generated reports and monitoring output

## Run the Project

Activate the virtual environment:

```bash
source .venv/bin/activate
source ./env.sh
```

Run tests:

```bash
python -m pytest -q
```

Run synthetic monitoring:

```bash
python scripts/synthetic_monitor.py
```

Run final validation:

```bash
./validate.sh
```

## Evidence
Task verification notes are maintained in the `evidence/` directory. Generated screenshots, reports and monitoring files are maintained in `artifacts/`
