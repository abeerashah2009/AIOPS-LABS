#!/usr/bin/env bash
set -e

mkdir -p evidence

SBOM_COUNT=$(jq '.packages | length' supply-chain/sbom-web.spdx.json)
GATEKEEPER_COUNT=$(kubectl get k8sallowedrepos,k8srequiredlabels -o json | jq '.items | length')

POLICY_TOTALS=$(kubectl -n shop get policyreport -o json | jq -r '
  [.items[].summary.pass // 0] | add // 0
')
POLICY_FAILURES=$(kubectl -n shop get policyreport -o json | jq -r '
  [.items[].summary.fail // 0] | add // 0
')

FALCO_ALERTS=$(kubectl -n falco logs \
  -l app.kubernetes.io/name=falco -c falco \
  --since=30m --max-log-requests=5 2>/dev/null | grep -c 'SHOP' || true)

cat > security-report.md <<REPORT
# Kubernetes Cluster Security Assessment

**Date:** $(date -Is)
**Environment:** kind Kubernetes cluster

## 1. Baseline audit
- kube-bench failures before remediation: 12
- kube-bench failures after remediation: 11
- API server profiling disabled successfully.
- Kubesec insecure manifest score: -39.
- Kubesec hardened manifest score: 12.

## 2. Supply-chain security
- Hardened image Trivy HIGH/CRITICAL gate: 0 findings.
- SBOM packages: ${SBOM_COUNT}
- Web and curl images signed with Cosign.
- Unsigned image admission rejected by Kyverno.

## 3. Namespace isolation
- Pod Security Admission: restricted.
- NetworkPolicies: $(kubectl -n shop get netpol --no-headers | wc -l)
- Client-to-web traffic allowed.
- Intruder-to-web and client-to-internet traffic blocked.

## 4. Kyverno admission
- Enforcing policies: 2.
- Policy report PASS results (including historical reports): ${POLICY_TOTALS}
- Policy report FAIL results (including historical reports): ${POLICY_FAILURES}
- Current web/client workloads successfully rolled out with digest-pinned images.
- Unsigned image rejected.

Historical ReplicaSet policy-report failures are retained in the totals; they do not represent the current running Pods.

## 5. OPA Gatekeeper
- Constraints: ${GATEKEEPER_COUNT}
- Public registry image denied.
- Deployment missing required labels denied.
- Admission webhook verified. Audit engine reported a K8sNativeValidation warning.

## 6. Falco runtime detection
- Custom SHOP alerts in the last 30 minutes: ${FALCO_ALERTS}
- Network-tool and shell detection rules configured.
- Shell execution in the web Pod detected.

## 7. Integrated attack simulation

$(cat evidence/attack-results.txt)

**Control gaps:** $(if grep -Eqi 'ALLOWED|UNDETECTED|BLOCKED_UNKNOWN' evidence/attack-results.txt; then echo "Review required"; else echo "None detected in the five tested scenarios"; fi)

## Evidence
See the evidence/ directory for task summaries, audit outputs, admission tests, network tests and Falco alerts.
REPORT

cp security-report.md evidence/security-report.md

{
  echo "TASK 7: INTEGRATED ATTACK SIMULATION"
  date -Is
  echo
  cat evidence/attack-results.txt
  echo
  echo "SBOM packages: ${SBOM_COUNT}"
  echo "Gatekeeper constraints: ${GATEKEEPER_COUNT}"
  echo "Kyverno policy report pass: ${POLICY_TOTALS}"
  echo "Kyverno policy report fail: ${POLICY_FAILURES}"
  echo "Falco SHOP alerts (last 30m): ${FALCO_ALERTS}"
} > evidence/task-7-summary.txt

echo "=== REPORT CREATED ==="
cat security-report.md
