#!/usr/bin/env bash
# smoke.sh [url] [expected-backends]
set -uo pipefail
URL="${1:-http://127.0.0.1:8080/}"
EXPECTED="${2:-${WEB_COUNT:-2}}"
for attempt in $(seq 1 60); do
  seen=$(for i in $(seq 1 "$((EXPECTED * 3))"); do
    curl -s --max-time 3 "$URL"
  done | grep -oE 'node=web[0-9]+' | sort -u | tr '\n' ' ')
  count=$(echo "$seen" | wc -w)
  if [ "$count" -ge "$EXPECTED" ]; then
    echo "SMOKE PASS: expected=${EXPECTED}, seen=${count}: ${seen}(attempt ${attempt})"
    exit 0
  fi
  sleep 3
done
echo "SMOKE FAIL: expected ${EXPECTED} backends, saw ${count:-0}: ${seen:-none}"
exit 1
