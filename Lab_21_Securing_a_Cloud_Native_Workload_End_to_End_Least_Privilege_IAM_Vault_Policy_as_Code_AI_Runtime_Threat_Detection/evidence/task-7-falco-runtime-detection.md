# Task 7: Runtime Threat Detection with Falco

## Implementation
- Falco deployed using modern eBPF driver.
- Custom Shop API Vault secret-read rule loaded.
- Allowed secret readers restricted to application and Vault processes.
- Runtime simulation performed using an interactive shell.
- Legitimate HTTPS traffic test attempted.

## Results
- Falco DaemonSet: 1/1 Ready.
- Unauthorized Vault secret reads: 3 Warning alerts.
- Interactive shell: Notice alert confirmed.
- TLS handshake: successful.
- HTTP response: 200 OK.
- curl reported exit code 56 while reading the response body.

## Evidence
- `falco-live.jsonl`
- `task-7-falco-verification.txt`

## Status
Custom secret detection and interactive shell detection verified.
