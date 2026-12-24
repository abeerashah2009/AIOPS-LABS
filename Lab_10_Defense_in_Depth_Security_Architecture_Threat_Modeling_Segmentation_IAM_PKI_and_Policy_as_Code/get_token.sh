#!/usr/bin/env bash
set -e
source "$(dirname "$0")/secrets/lab.env"
v="${1^^}_PW"
curl -fsS http://localhost:8081/realms/medledger/protocol/openid-connect/token \
  -d client_id=portal -d grant_type=password -d scope=openid \
  --data-urlencode "username=$1" \
  --data-urlencode "password=${2:-${!v}}" | jq -r '.access_token'
