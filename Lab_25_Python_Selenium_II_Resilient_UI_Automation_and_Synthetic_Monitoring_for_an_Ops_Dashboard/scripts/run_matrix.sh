#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

for browser in chrome firefox; do
    echo "=== $browser ==="
    python -m pytest -q -n 2 --browser "$browser" \
        --junitxml="artifacts/junit-$browser.xml"
done

python scripts/summarise_junit.py --strict \
    artifacts/junit-chrome.xml artifacts/junit-firefox.xml
