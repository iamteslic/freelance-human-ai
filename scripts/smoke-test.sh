#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

python3 automation/website-audit/check.py https://example.com "$OUT/audit.json"
python3 automation/email-deliverability/check.py example.com "$OUT/mail.json"
python3 automation/accessibility-audit/check.py https://example.com "$OUT/a11y.json"
python3 automation/ai-visibility/check.py https://example.com "$OUT/ai.json"
python3 automation/security-headers/check.py https://example.com "$OUT/headers.json"
python3 automation/hreflang/check.py fixture:demo-company.ru "$OUT/hreflang.json"
python3 automation/access-statement/generate.py --out "$OUT/statement.html"
python3 automation/python-data/clean_csv.py automation/python-data/sample.csv "$OUT/clean.csv"

for f in audit.json mail.json a11y.json ai.json headers.json hreflang.json statement.html clean.csv; do
  test -s "$OUT/$f"
done
echo "Smoke-test OK"
