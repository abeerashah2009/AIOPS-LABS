#!/usr/bin/env bash
echo "== $(hostname) interfaces =="
ip -brief address | grep -v '^lo'
echo "== listening TCP sockets =="
ss -ltn | awk 'NR>1 {print $4}'
echo "== peer reachability =="
for ip in "$@"; do
  if ping -c1 -W2 "$ip" >/dev/null 2>&1; then
    echo "$ip reachable"
  else
    echo "$ip UNREACHABLE"
  fi
done
