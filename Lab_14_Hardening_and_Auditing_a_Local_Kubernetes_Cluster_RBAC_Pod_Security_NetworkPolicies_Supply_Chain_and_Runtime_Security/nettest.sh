#!/usr/bin/env bash
set -u

test_api() {
  label="$1"
  namespace="$2"
  pod="$3"

  echo "---- $label -> API ----"
  if kubectl -n "$namespace" exec "$pod" -- python -c \
    'import urllib.request; r=urllib.request.urlopen("http://api.shop.svc.cluster.local:8080/",timeout=3); print(r.status)' \
    2>/dev/null | grep -qx '200'; then
    echo "ALLOWED"
  else
    echo "BLOCKED"
  fi
}

test_api "FRONTEND" shop deploy/frontend
test_api "INTRUDER" shop intruder
test_api "LEGACY TOOLBOX" legacy-tools toolbox

echo "---- FRONTEND -> INTERNET ----"
if kubectl -n shop exec deploy/frontend -- python -c \
  'import urllib.request; r=urllib.request.urlopen("https://example.com",timeout=4); print(r.status)' \
  2>/dev/null | grep -qx '200'; then
  echo "ALLOWED"
else
  echo "BLOCKED"
fi
