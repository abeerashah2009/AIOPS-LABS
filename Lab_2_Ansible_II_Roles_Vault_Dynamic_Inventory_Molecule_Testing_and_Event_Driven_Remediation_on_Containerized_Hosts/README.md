# AIOps Ansible II — Lab 2

## Project Overview

**Lab:** Ansible II — Roles, Vault, Dynamic Inventory, Molecule Testing and Event-Driven Remediation on Containerized Hosts

**Repository:** AIOPS-LABS

**Project directory:** `Lab_2_Ansible_II_Roles_Vault_Dynamic_Inventory_Molecule_Testing_and_Event_Driven_Remediation_on_Containerized_Hosts`

This lab demonstrates an Ansible automation environment using Docker-based managed hosts, dynamic inventory, reusable roles, encrypted credentials, production linting, Molecule testing and Event-Driven Ansible (EDA).

All lab project files and evidence are maintained inside this directory. Credentials and private keys are stored outside the Git repository.

---

## 1. Environment and Prerequisites

### Main software

- Ubuntu 24.04 host
- Python 3.12.3
- Ansible Core 2.16.20
- ansible-lint 24.12.2
- Molecule 24.12.0
- molecule-plugins 23.6.0
- ansible-rulebook 1.1.7
- Docker Engine 29.10.2
- Docker Compose 5.8.1
- OpenJDK 17.0.21.1

### Python environment

The isolated Python environment is located in `ansible2/`.

It is intentionally excluded from Git because virtual environments contain generated dependencies and machine-specific files.

### Evidence

`evidence/environment-setup.txt`

---

## 2. Task 1 — Containerized Managed Hosts

### Objective

Create three Docker-managed Ubuntu hosts accessible over SSH so Ansible can administer them remotely.

### Implementation

Created three managed hosts:

| Host | Role | SSH Port | Application Port |
|---|---|---:|---:|
| web1 | Web | 2221 | 8081 |
| web2 | Web | 2222 | 8082 |
| db1 | Database | 2223 | Not published |

Main files:

- `hosts/Dockerfile`
- `hosts/compose.yml`
- `hosts/authorized_keys`

Docker labels identify the lab, environment and host role.

A dedicated SSH keypair was generated. The private key remains outside the repository. The public key is used by the managed-host image.

### Verification

- Docker Compose created all three containers.
- SSH connectivity succeeded for web1, web2 and db1.
- Sudo access was verified.
- Python 3.12.3 was available on all managed hosts.

### Evidence

`evidence/task-1-managed-hosts.txt`

---

## 3. Task 2 — Dynamic Docker Inventory

### Objective

Discover managed hosts automatically from Docker rather than maintaining a static host list.

### Implementation

Installed the required Ansible collections:

- `community.docker`
- `ansible.eda`

Created:

- `requirements.yml`
- `inventory/aiops.docker.yml`
- `inventory/group_vars/all/connection.yml`

The Docker inventory plugin discovers containers and groups them using Docker labels.

Dynamic groups include:

- `role_web`
- `role_db`
- `env_prod`

SSH connection variables are defined centrally.

### Verification

- Inventory graph showed all three managed hosts.
- Ansible ping succeeded on web1, web2 and db1.
- Privilege escalation succeeded on both web hosts.

### Evidence

`evidence/task-2-dynamic-inventory.txt`

---

## 4. Task 3 — Reusable Web Application Role

### Objective

Build a reusable Ansible role for deploying and managing an Nginx web application.

### Implementation

Role directory:

`roles/webapp/`

Main role files:

- `defaults/main.yml`
- `meta/main.yml`
- `tasks/main.yml`
- `handlers/main.yml`
- `templates/webapp.conf.j2`
- `README.md`

The role includes:

1. API token validation.
2. Nginx package installation.
3. Configuration template deployment.
4. Default-site removal and application-site activation.
5. Nginx configuration validation.
6. Nginx service management.
7. Handler-based configuration reload.

The role uses defaults so deployment settings can be overridden by inventory variables.

The token validation task avoids displaying sensitive values in output.

### Evidence

`evidence/task-3-webapp-role.txt`

---

## 5. Task 4 — Ansible Vault and Site Deployment

### Objective

Protect sensitive values and deploy the web application through a central site playbook.

### Implementation

Created encrypted Vault variables for sensitive application and database credentials.

Main files:

- `inventory/group_vars/role_web/vars.yml`
- `inventory/group_vars/role_web/vault.yml`
- `inventory/group_vars/role_db/vars.yml`
- `playbooks/site.yml`

The Vault password file is stored outside the repository at:

`~/.ansible/vault_pass_aiops`

It must never be committed or shared.

The web application deployment uses the reusable `webapp` role.

### Verification

- Encrypted Vault header verified.
- Site playbook executed successfully.
- A subsequent run confirmed idempotence with zero changes.
- Web application health endpoint returned HTTP success.
- Unauthenticated API access returned HTTP 401.
- Nginx configuration permissions were verified as 0640.

### Security

Never place decrypted Vault contents, passwords, API tokens or private credentials in evidence files.

### Evidence

`evidence/task-4-vault-site.txt`

---

## 6. Task 5 — Production Ansible Linting

### Objective

Apply production-level Ansible linting and improve playbook quality.

### Implementation

Created `.ansible-lint` with the production profile and appropriate exclusions.

The legacy playbook was deliberately tested with poor practices to identify lint findings, then corrected.

The corrected playbooks use:

- Fully qualified collection names.
- Descriptive task names.
- Explicit file permissions.
- Appropriate module states.
- Consistent privilege escalation.
- Improved task structure.

### Verification

Production lint completed with:

**0 failures and 0 warnings.**

The corrected legacy playbook also executed against both web hosts.

### Evidence

`evidence/task-5-ansible-lint.txt`

---

## 7. Task 6 — Molecule Docker Testing

### Objective

Test the webapp role in an isolated Docker environment using Molecule.

### Implementation

Created the default Molecule scenario:

`roles/webapp/molecule/default/`

Files:

- `molecule.yml`
- `converge.yml`
- `verify.yml`

The scenario builds and configures a test instance, applies the webapp role and checks application behavior.

Verification includes:

- Health endpoint response.
- Application JSON response.
- Unauthorized API response.
- Authenticated API response.
- Nginx configuration permissions.

### Verification

The complete Molecule test sequence succeeded.

The idempotence test completed successfully, and the verifier passed.

An intentional non-idempotent task was also introduced temporarily to confirm that Molecule detects unwanted changes. The task was subsequently removed and the original role restored.

The test instance was destroyed after testing.

### Note

The `molecule login` TTY issue did not affect the automated Molecule test sequence.

### Evidence

`evidence/task-6-molecule.txt`

---

## 8. Task 7 — Event-Driven Ansible Remediation

### Objective

Build an automated self-healing workflow that detects web application failures and restarts the affected service.

### Components

- Alertmanager
- Ansible Rulebook
- EDA Alertmanager event source
- Health probe script
- Ansible remediation playbook
- Docker-managed web hosts

### Main files

- `eda/alertmanager.yml`
- `eda/compose.yml`
- `eda/probe.sh`
- `rulebooks/webapp-remediation.yml`
- `playbooks/remediate.yml`

### Event flow

1. The health probe checks web1 and web2.
2. If a health check fails, the probe submits a `WebappDown` alert.
3. Alertmanager forwards the event to the EDA webhook.
4. The rulebook checks the alert name and firing status.
5. EDA runs the remediation playbook against the affected host.
6. The playbook validates the Nginx configuration.
7. Nginx is ensured to be running.
8. The health endpoint is checked again.
9. A remediation entry is written to the host audit log.
10. Resolved alerts are logged by the rulebook.

### Verification

The web1 Nginx service was deliberately stopped to simulate an outage.

Observed results:

- Probe detected web1 as DOWN.
- Alertmanager received the `WebappDown` alert.
- EDA triggered the remediation playbook.
- Nginx restarted successfully.
- Web1 health endpoint returned `{"status":"ok"}`.
- Audit entry was recorded at `/var/log/aiops-remediation.log`.
- Resolved event was logged.
- Rulebook and remediation playbook lint passed with zero failures and zero warnings.

### Evidence

`evidence/task-7-eda-remediation.txt`

---

## 9. Security and Git Hygiene

The following files and material must remain outside Git:

- `ansible2/` virtual environment.
- SSH private key.
- Ansible Vault password file.
- Decrypted secrets.
- API tokens and database passwords.
- Private certificates and keys.
- Runtime logs and process files.
- Python caches and generated test artifacts.

The encrypted Vault file is intentionally retained as project configuration.

The public SSH key in `hosts/authorized_keys` is required by the managed-host build and is not a private key.

Before committing:

1. Review `.gitignore`.
2. Inspect staged filenames and file sizes.
3. Confirm private credentials are not staged.
4. Confirm the Vault file remains encrypted.
5. Run `git diff --cached --check`.
6. Stage only the Lab 2 project directory.
7. Verify the local commit against `origin/main`.

---

## 10. Evidence Index

| File | Purpose |
|---|---|
| `environment-setup.txt` | Software and environment verification |
| `task-1-managed-hosts.txt` | Docker hosts and SSH verification |
| `task-2-dynamic-inventory.txt` | Dynamic inventory and Ansible connectivity |
| `task-3-webapp-role.txt` | Web application role structure |
| `task-4-vault-site.txt` | Vault, deployment, health and permissions |
| `task-5-ansible-lint.txt` | Production lint results |
| `task-6-molecule.txt` | Molecule testing and idempotence |
| `task-7-eda-remediation.txt` | Alert-driven remediation and resolution |

All evidence files are stored under `evidence/`.

---

## 11. Final Lab Summary

This project demonstrates an end-to-end Ansible automation workflow:

- Containerized infrastructure.
- Dynamic host discovery.
- Reusable role-based configuration.
- Encrypted secret management.
- Production linting.
- Automated Molecule testing.
- Event-driven monitoring and remediation.

The final objective is to maintain a clean, secure and reproducible project with supporting evidence for all seven tasks.
