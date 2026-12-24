#!/usr/bin/env bash
set -euo pipefail
SAMPLES="${1:-5}"
API_URL="http://127.0.0.1:8000"
COMPOSE="$HOME/AIOPS-LABS/Lab_9_Docker_Deep_Dive_II_Building_Hardening_and_Operating_a_Containerised_AIOps_Anomaly_Detection_Service/compose.yaml"
CID=$(docker compose -f "$COMPOSE" ps -q api)
anomalies=0

for i in $(seq 1 "$SAMPLES"); do
  read -r CPU MEM < <(docker stats --no-stream --format '{{.CPUPerc}} {{.MemPerc}}' "$CID" | tr -d '%')
  LAT=$(curl -s -o /dev/null -w '%{time_total}' "$API_URL/healthz" | awk '{printf "%.2f", $1*1000}')
  RES=$(curl -s -X POST "$API_URL/predict" -H 'Content-Type: application/json' \
    -d "{\"cpu\":$CPU,\"mem\":$MEM,\"latency_ms\":$LAT}")
  LABEL=$(echo "$RES" | jq -r .label)
  echo "$(date +%T) cpu=${CPU}% mem=${MEM}% latency=${LAT}ms -> $(echo "$RES" | jq -c '{label,score}')"
  if [ "$LABEL" = "anomaly" ]; then anomalies=$((anomalies+1)); fi
  sleep 2
done

if [ "$anomalies" -gt 0 ]; then exit 2; fi
exit 0
