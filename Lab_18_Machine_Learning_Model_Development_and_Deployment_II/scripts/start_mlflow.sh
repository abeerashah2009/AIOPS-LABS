#!/usr/bin/env bash
set -euo pipefail
BASE="$HOME/AIOPS-LABS/Lab_18_Machine_Learning_Model_Development_and_Deployment_II/mlflow"
mkdir -p "$BASE/artifacts"

if curl -sf http://127.0.0.1:5000/health >/dev/null; then
  echo "MLflow already running"
  exit 0
fi

source "$HOME/AIOPS-LABS/Lab_18_Machine_Learning_Model_Development_and_Deployment_II/.venv/bin/activate"

nohup mlflow server \
  --backend-store-uri "sqlite:///$BASE/mlflow.db" \
  --artifacts-destination "$BASE/artifacts" \
  --host 127.0.0.1 --port 5000 --workers 1 \
  > "$BASE/server.log" 2>&1 &

echo "Waiting for MLflow..."
for i in $(seq 1 60); do
  if curl -sf http://127.0.0.1:5000/health >/dev/null; then
    echo "MLflow is up"
    exit 0
  fi
  sleep 2
done

echo "MLflow failed. Check: $BASE/server.log"
exit 1
