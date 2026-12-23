#!/usr/bin/env bash
set -euo pipefail
dir="${1:?usage: $0 DIR}"
for f in "$dir"/*.log; do
  [[ -e "$f" ]] || continue
  count="$(grep -c ERROR "$f" || true)"
  if (( count > 0 )); then
    echo "$f has $count errors"
  fi
done
cd "$dir" || exit 1
rm -rf -- "${dir:?}/tmp/"*
