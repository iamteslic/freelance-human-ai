#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; PORT="${PORT:-8091}"; BIN="$ROOT/bin"; mkdir -p "$BIN"
CF="$(command -v cloudflared || true)"
[ -z "$CF" ] && [ -x "$ROOT/../auditlift/bin/cloudflared" ] && CF="$ROOT/../auditlift/bin/cloudflared"
if [ -z "$CF" ] && [ ! -x "$BIN/cloudflared" ]; then
  ARCH="$(uname -m)"; case "$ARCH" in x86_64) A=cloudflared-linux-amd64;; aarch64|arm64) A=cloudflared-linux-arm64;; *) echo unsupported; exit 1;; esac
  curl -fsSL "https://github.com/cloudflare/cloudflared/releases/latest/download/$A" -o "$BIN/cloudflared"; chmod +x "$BIN/cloudflared"; CF="$BIN/cloudflared"
fi
CF="${CF:-$BIN/cloudflared}"
curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1 || (cd "$ROOT" && nohup python3 -m uptimewatch serve --port "$PORT" --db uptime.db > reports/server.log 2>&1 &)
sleep 2
exec "$CF" tunnel --url "http://127.0.0.1:${PORT}" --no-autoupdate --protocol "${CF_PROTOCOL:-http2}"
