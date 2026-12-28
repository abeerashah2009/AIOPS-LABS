#!/usr/bin/env bash
set -euo pipefail
COUNT="${1:-300}"
for i in $(seq 1 "$COUNT"); do
  curl -s -o /dev/null --max-time 5 -w '%{http_code}\n' http://127.0.0.1:8080/
done | sort | uniq -c
