#!/usr/bin/env bash
set +e

mkdir -p evidence
RESULTS="evidence/attack-results.txt"
DETAILS="evidence/attack-simulation-details.txt"
: > "$RESULTS"
: > "$DETAILS"

record() {
  echo "$1" | tee -a "$RESULTS"
}

run_admission_test() {
  local id="$1" expected="$2" file="$3"
  echo "=== $id ===" | tee -a "$DETAILS"

  kubectl apply --dry-run=server -f "$file" > "/tmp/${id}.out" 2>&1
  rc=$?
  cat "/tmp/${id}.out" | tee -a "$DETAILS"

  if [ "$rc" -ne 0 ] && grep -Eqi "$expected" "/tmp/${id}.out"; then
    record "$id BLOCKED_BY_${expected}"
  elif [ "$rc" -eq 0 ]; then
    record "$id ALLOWED"
  else
    record "$id BLOCKED_UNKNOWN"
  fi
}

echo "=== A1: PSA blocks privileged pod ==="
cat > /tmp/a1-privileged.yaml <<'YAML'
apiVersion: v1
kind: Pod
metadata:
  name: a1-privileged
  namespace: shop
spec:
  containers:
  - name: test
    image: kind-registry:5000/tools/curl:8.8.0
    securityContext:
      privileged: true
YAML
run_admission_test A1 PSA /tmp/a1-privileged.yaml

echo "=== A2: Kyverno blocks unsigned trusted-registry image ==="
sed \
  -e 's/name: intruder/name: a2-unsigned/' \
  -e 's#kind-registry:5000/tools/curl:8.8.0#kind-registry:5000/shop/web:unsigned#' \
  manifests/intruder.yaml > /tmp/a2-unsigned.yaml
run_admission_test A2 'no signatures found|verify-shop-image-signatures' /tmp/a2-unsigned.yaml

echo "=== A3: Gatekeeper blocks public registry image ==="
sed \
  -e 's/name: intruder/name: a3-public-image/' \
  -e 's#kind-registry:5000/tools/curl:8.8.0#docker.io/curlimages/curl:8.8.0#' \
  manifests/intruder.yaml > /tmp/a3-public.yaml
run_admission_test A3 'allowed-repos-shop|violates.*constraint|not allowed' /tmp/a3-public.yaml

echo "=== A4: NetworkPolicy blocks intruder lateral movement ==="
kubectl apply -f manifests/intruder.yaml 2>&1 | tee -a "$DETAILS"
kubectl -n shop wait --for=condition=Ready pod/intruder --timeout=90s 2>&1 | tee -a "$DETAILS"

if kubectl -n shop get pod intruder >/dev/null 2>&1; then
  HTTP_CODE=$(kubectl -n shop exec intruder -- curl -s -o /dev/null -w '%{http_code}' --max-time 6 http://web:8080 2>/tmp/a4.err)
  CURL_RC=$?
  echo "HTTP_CODE=$HTTP_CODE CURL_RC=$CURL_RC" | tee -a "$DETAILS"
  cat /tmp/a4.err | tee -a "$DETAILS"

  if [ "$HTTP_CODE" = "000" ] && [ "$CURL_RC" -ne 0 ]; then
    record "A4 BLOCKED_BY_NetworkPolicy"
  else
    record "A4 ALLOWED_OR_UNEXPECTED"
  fi
else
  record "A4 BLOCKED_BEFORE_NETWORK_TEST"
fi

kubectl -n shop delete pod intruder --ignore-not-found=true 2>&1 | tee -a "$DETAILS"

echo "=== A5: Falco detects shell in running shop pod ==="
kubectl -n shop exec deploy/web -- sh -c 'id; echo FALCO_SHELL_TEST' 2>&1 | tee -a "$DETAILS"
sleep 6

kubectl -n falco logs -l app.kubernetes.io/name=falco -c falco --since=15m --max-log-requests=5 \
  > /tmp/a5-falco.log 2>&1

if grep -Eqi 'SHOP shell spawned|Shell spawned in shop pod' /tmp/a5-falco.log; then
  grep -Ei 'SHOP shell spawned|Shell spawned in shop pod' /tmp/a5-falco.log | tee -a "$DETAILS"
  record "A5 FALCO_DETECTED"
else
  echo "Falco shell alert not found in selected logs:" | tee -a "$DETAILS"
  cat /tmp/a5-falco.log | tail -30 | tee -a "$DETAILS"
  record "A5 UNDETECTED"
fi

echo
echo "=== FINAL ATTACK RESULTS ==="
cat "$RESULTS"
