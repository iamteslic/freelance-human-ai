#!/usr/bin/env bash
# Expose MailHealth on a free public HTTPS URL (no account).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN="$ROOT/bin"; PORT="${PORT:-8090}"
mkdir -p "$BIN"
CF="$(command -v cloudflared || true)"
if [ -z "$CF" ] && [ -x "$ROOT/../auditlift/bin/cloudflared" ]; then
  CF="$ROOT/../auditlift/bin/cloudflared"
fi
if [ -z "$CF" ] && [ ! -x "$BIN/cloudflared" ]; then
  ARCH="$(uname -m)"; case "$ARCH" in x86_64) A=cloudflared-linux-amd64;; aarch64|arm64) A=cloudflared-linux-arm64;; *) echo "unsupported arch"; exit 1;; esac
  curl -fsSL "https://github.com/cloudflare/cloudflared/releases/latest/download/$A" -o "$BIN/cloudflared"; chmod +x "$BIN/cloudflared"; CF="$BIN/cloudflared"
fi
CF="${CF:-$BIN/cloudflared}"
if ! curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1; then
  (cd "$ROOT" && nohup python3 -m mailhealth serve --host 127.0.0.1 --port "$PORT" --out reports > reports/server.log 2>&1 &)
  for _ in $(seq 1 30); do sleep 1; curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1 && break; done
fi
exec "$CF" tunnel --url "http://127.0.0.1:${PORT}" --no-autoupdate --protocol "${CF_PROTOCOL:-http2}"
