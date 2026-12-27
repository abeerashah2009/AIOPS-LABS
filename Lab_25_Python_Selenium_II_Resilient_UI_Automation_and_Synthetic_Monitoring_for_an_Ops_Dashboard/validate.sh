#!/usr/bin/env bash
set -u
cd "$LAB_HOME" || exit 1
source .venv/bin/activate
source ./env.sh
curl -fsS "http://localhost:5000/admin/latency?ms=800" >/dev/null

PASS=0; FAIL=0
check() {
  local name="$1"
  shift
  if "$@" >/dev/null 2>&1; then
    echo "[PASS] $name"; PASS=$((PASS+1))
  else
    echo "[FAIL] $name"; FAIL=$((FAIL+1))
  fi
}
check health curl -fsS http://localhost:5000/healthz
check grid bash -c 'curl -fsS localhost:4444/status | jq -e ".value.ready == true"'
check smoke_chrome python scripts/smoke_remote.py chrome
check waits python -m pytest -q tests/unit/test_waits_unit.py
check slo python -m pytest -q tests/unit/test_slo_unit.py
check pom python -m pytest -q tests/test_login.py tests/test_dashboard.py
check interactions python -m pytest -q tests/test_interactions.py tests/test_refresh.py
check incidents python -m pytest -q tests/test_incidents.py
check uploads bash -c 'docker compose exec -T opsboard ls /tmp/uploads | grep -q valid-critical-db.log'
check junit python scripts/summarise_junit.py --strict artifacts/junit-chrome.xml artifacts/junit-firefox.xml
check failure_artifacts bash -c 'ls artifacts/FAILED_chrome_*demo_failure*.png'
check synthetic python scripts/synthetic_monitor.py --jsonl /tmp/validate.jsonl --prom /tmp/validate.prom
check breach_history bash -c 'jq -s -e "map(select((.breaches|length)>0)) | length >= 2" artifacts/synthetic.jsonl'
check prometheus grep -q '^opsboard_synthetic_success' artifacts/synthetic.prom
echo "Result: $PASS passed, $FAIL failed"
[ "$FAIL" -eq 0 ]
