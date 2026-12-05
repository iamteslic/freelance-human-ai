#!/usr/bin/env bash
# Re-audit every client in a CSV, write reports + progress email drafts.
# Usage: ./deploy/weekly-monitor.sh [clients.csv]
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CLIENTS="${1:-$ROOT/sales/clients.example.csv}"
cd "$ROOT"
mkdir -p reports/monitor/logs
LOG="reports/monitor/logs/$(date +%Y%m%d-%H%M).log"
python3 -m auditlift monitor "$CLIENTS" --out reports/monitor --pages 15 --brand brand.json 2>&1 | tee "$LOG"
echo "Done. Drafts in reports/monitor/drafts, summary in reports/monitor/monitor-summary.md"
