#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/check-links.py
python3 scripts/check-sensitive.py
bash scripts/smoke-test.sh
echo "Repository checks OK"
