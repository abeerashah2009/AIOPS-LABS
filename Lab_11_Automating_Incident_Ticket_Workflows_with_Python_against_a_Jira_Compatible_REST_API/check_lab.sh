#!/usr/bin/env bash
set -u
cd ~/AIOPS-LABS/Lab_11_Automating_Incident_Ticket_Workflows_with_Python_against_a_Jira_Compatible_REST_API || exit 1
source .venv/bin/activate
source .env

pass=0
fail=0

check() {
  local desc="$1"; shift
  if "$@" >/dev/null 2>&1; then
    echo "PASS  $desc"
    pass=$((pass+1))
  else
    echo "FAIL  $desc"
    fail=$((fail+1))
  fi
}

check_grep() {
  local desc="$1"
  local expected="$2"
  shift 2
  local output
  if output="$("$@" 2>&1)" && printf '%s\n' "$output" | grep -Fq "$expected"; then
    echo "PASS  $desc"
    pass=$((pass+1))
  else
    echo "FAIL  $desc"
    printf '%s\n' "$output"
    fail=$((fail+1))
  fi
}

reset() {
  curl -sf -X POST "$JIRA_URL/_mock/reset" >/dev/null
}

echo "=== LAB 11 FULL VALIDATION ==="

check "T1 mock Jira version" bash -c 'curl -sf "$JIRA_URL/rest/api/2/serverInfo" | jq -r .version | grep -qx 9.12.0'
check "T1 unauthenticated request rejected" bash -c '[ "$(curl -s -o /dev/null -w "%{http_code}" "$JIRA_URL/rest/api/2/myself")" = "401" ]'

reset
check_grep "T2 requests client demo" "After transition: In Progress" python client_demo.py

reset
check_grep "T3 Jira lifecycle" "Final status: Resolved" python triage.py

reset
check_grep "T4 alert automation first run" "'created': 3" python alert_processor.py
check_grep "T4 alert deduplication second run" "'created': 1, 'commented': 3" python alert_processor.py

check "T5 WireMock running with five mappings" bash -c '[ "$(sudo docker inspect -f "{{.State.Running}}" wiremock)" = "true" ] && [ "$(curl -s localhost:8080/__admin/mappings | jq .meta.total)" = "5" ]'
check_grep "T5 retry demo" "after 3 attempts" python resilience_demo.py

check "T6 pytest suite: 12 passed" bash -c 'pytest -q 2>&1 | tail -n 1 | grep -q "12 passed"'

reset
curl -sf -X POST "$JIRA_URL/_mock/seed?count=40" >/dev/null
check_grep "T7 first run escalates eight incidents" "Escalated 8 stale incident(s)" python report.py
check "T7 MTTR figures" bash -c 'grep -qx "Highest,8,4.62,4,5" reports/mttr_by_priority.csv && grep -qx "High,8,7.62,8,2" reports/mttr_by_priority.csv'
check_grep "T7 second run is idempotent" "Escalated 0 stale incident(s)" python report.py

echo "-----------------------------------"
echo "PASS: $pass   FAIL: $fail"
[ "$fail" -eq 0 ]
