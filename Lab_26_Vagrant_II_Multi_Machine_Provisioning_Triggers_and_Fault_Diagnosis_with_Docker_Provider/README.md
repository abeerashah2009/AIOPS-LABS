# Lab 26: Vagrant II — Multi-Machine Provisioning, Triggers and Fault Diagnosis

## Lab Overview

This lab focuses on building, provisioning, managing and troubleshooting a multi-machine environment using Vagrant and Docker.

The lab also demonstrates Ansible automation, Nginx load balancing, lifecycle triggers and an AIOps monitoring loop.

## Objectives

- Build a custom Docker base image.
- Configure Vagrant with Docker provider.
- Provision multiple machines using a data-driven Vagrantfile.
- Automate configuration using shell scripts.
- Use Ansible for application provisioning.
- Configure Vagrant lifecycle triggers.
- Troubleshoot common infrastructure failures.
- Implement fault injection, anomaly detection and remediation.
- Dynamically scale web nodes.

## Technologies Used

- Ubuntu 24.04
- Docker Engine
- Vagrant 2.4.3
- Ansible Core 2.17.7
- Python 3
- Nginx
- Bash
- YAML
- SSH

## Project Architecture

The default environment contains three machines.

| Machine | Role | Private IP | SSH Port |
|---|---|---|---|
| web1 | Web Server | 172.30.50.11 | 2211 |
| web2 | Web Server | 172.30.50.12 | 2212 |
| lb | Load Balancer | 172.30.50.10 | 2210 |

The Nginx load balancer listens on:

http://127.0.0.1:8080/

## Task 1: Custom Docker Base Image

Created a custom Ubuntu 24.04 Docker image named:

`aiops/vagrant-base:24.04`

Configured:
- OpenSSH server.
- Vagrant user.
- SSH public-key authentication.
- Passwordless sudo.
- Python and required system utilities.

Verified SSH connectivity and user permissions.

The private SSH key is stored outside the GitHub repository.

## Task 2: Single-Machine Vagrant Lifecycle

Created a Docker-backed Vagrant machine named `sandbox`.

Performed:
- Vagrant validation.
- Machine startup.
- SSH connectivity testing.
- Shared-folder testing.
- Halt and restart operations.
- Machine destruction.

Verified that the machine lifecycle worked successfully.

## Task 3: Data-Driven Multi-Machine Provisioning

Created `nodes.yml` to define machine configuration.

Configured:
- Web nodes.
- Load balancer.
- Private IP addresses.
- SSH forwarded ports.
- Memory limits.
- Docker networking.

Used the Vagrantfile to dynamically create machines from YAML configuration.

Verified machine connectivity and communication between nodes.

## Task 4: Shell Provisioners

Created shell provisioning scripts:

- `scripts/bootstrap.sh`
- `scripts/diag.sh`

Configured:
- Package installation.
- Node environment information.
- Node role configuration.
- Network diagnostics.
- Always-run and manual provisioners.

Verified environment variables and peer connectivity.

## Task 5: Ansible Provisioning

Created an Ansible playbook:

`ansible/site.yml`

Configured:
- Web server provisioning.
- Load balancer provisioning.
- Nginx installation.
- Application templates.
- Backend configuration.
- Health endpoints.
- Ansible groups and extra variables.

Verified:
- Successful provisioning.
- Nginx configuration.
- Backend communication.
- Idempotency with zero changes on repeated provisioning.

## Task 6: Vagrant Triggers and Lifecycle Operations

Implemented lifecycle triggers for:

- Before machine startup.
- After load balancer startup.
- After provisioning.
- Before web-node destruction.

Created a host-side smoke test:

`scripts/smoke.sh`

Verified:
- Both web backends responded.
- Load balancer failover.
- Log archiving before destruction.
- Web-node recreation.
- Automatic provisioning after recreation.

## Task 7: Systematic Troubleshooting

Simulated and resolved five infrastructure faults:

1. Invalid YAML indentation.
2. Missing SSH private key.
3. Host forwarded-port collision.
4. Undefined Ansible variable.
5. Invalid Nginx upstream configuration.

Verified that each issue was detected and corrected.

Final validation confirmed:
- Valid Vagrant configuration.
- Working SSH connectivity.
- Successful Ansible provisioning.
- Valid Nginx configuration.
- Healthy load balancer.

## Task 8: AIOps Loop — Inject, Detect and Remediate

Created the following scripts:

- `scripts/traffic.sh`
- `scripts/collect.sh`
- `scripts/detect.py`

Created test fixtures:

- `tests/healthy.jsonl`
- `tests/faulty.jsonl`
- `tests/slow.jsonl`

### Baseline Testing

Generated HTTP traffic and collected logs from the load balancer and web nodes.

Verified that all nodes reported healthy status.

### Fault Injection

Configured web2 with a 30% simulated HTTP 503 fault rate.

Generated traffic and detected an increased error rate.

The detector identified web2 as the probable source of the anomaly.

### Remediation

Reset the web2 fault rate to zero.

Re-provisioned the affected machine using Ansible.

Repeated traffic generation and log analysis.

Verified that all nodes returned to healthy status.

### Dynamic Scaling

Tested the environment with three web nodes using:

`WEB_COUNT=3`

Verified:
- web1, web2 and web3 startup.
- Dynamic Nginx upstream configuration.
- Backend health checks.
- Request-ID correlation.
- Log collection and anomaly detection.

Scaled back to two web nodes and verified the updated load balancer configuration.

## Validation Results

- Vagrant configuration validation: PASS.
- Docker base image: PASS.
- SSH connectivity: PASS.
- Multi-machine provisioning: PASS.
- Shell provisioners: PASS.
- Ansible provisioning: PASS.
- Ansible idempotency: PASS.
- Nginx configuration tests: PASS.
- Lifecycle triggers: PASS.
- Load balancer smoke test: PASS.
- Fault diagnosis and recovery: PASS.
- AIOps anomaly detection: PASS.
- Dynamic scaling: PASS.
- Final live detector test: All nodes healthy.

## Project Structure

- `base/` — Docker base image and public SSH key.
- `ansible/` — Ansible playbook, variables and templates.
- `scripts/` — Provisioning, diagnostics, traffic and detection scripts.
- `tests/` — Healthy and faulty log fixtures.
- `evidence/` — Task-by-task execution evidence.
- `Vagrantfile` — Multi-machine infrastructure configuration.
- `nodes.yml` — Machine definitions.
- `.gitignore` — Excludes runtime and sensitive files.

## Security and Best Practices

- Private SSH key remains outside the repository.
- SSH key authentication is used.
- Passwordless sudo is configured for the lab guest.
- Runtime logs and generated data are excluded from Git.
- Virtual environments and cache files are excluded.
- Only relevant lab files and evidence are committed.

## Conclusion

Successfully completed the Vagrant II lab by building a multi-machine Docker environment, automating provisioning with Ansible, implementing lifecycle triggers, troubleshooting infrastructure faults and developing an AIOps loop for anomaly detection and remediation.
