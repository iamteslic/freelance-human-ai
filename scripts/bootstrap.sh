#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
bash scripts/smoke-test.sh
echo "Готово. Активируйте окружение: source .venv/bin/activate"
