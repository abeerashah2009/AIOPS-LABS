#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
vagrant ssh-config > .ssh_config 2>/dev/null
mkdir -p data
if [ "${1:-}" = "--reset" ]; then
  rm -f data/*.jsonl
fi
for n in $(docker ps --format '{{.Names}}' | grep -E '^(web[0-9]+|lb)$' | sort -V); do
  if [ "$n" = lb ]; then log=/var/log/nginx/lb.json; else log=/var/log/nginx/access.json; fi
  if [ "${1:-}" = "--reset" ]; then
    ssh -F .ssh_config "$n" "sudo truncate -s 0 $log"
    rm -f "data/$n.jsonl"
  else
    ssh -F .ssh_config "$n" "sudo cat $log" > "data/$n.jsonl"
    echo "collected $(wc -l < "data/$n.jsonl") lines from $n"
  fi
done
