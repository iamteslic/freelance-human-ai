#!/usr/bin/env bash
# Expose the local AuditLift app on a public HTTPS URL without an account.
# Downloads cloudflared into ./bin on first run. Stop with Ctrl+C.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN="$ROOT/bin"
PORT="${PORT:-8080}"

mkdir -p "$BIN"

if ! command -v cloudflared >/dev/null 2>&1 && [ ! -x "$BIN/cloudflared" ]; then
  echo "Downloading cloudflared…"
  ARCH="$(uname -m)"
  case "$ARCH" in
    x86_64) ASSET="cloudflared-linux-amd64" ;;
    aarch64|arm64) ASSET="cloudflared-linux-arm64" ;;
    *) echo "Unsupported architecture: $ARCH"; exit 1 ;;
  esac
  curl -fsSL "https://github.com/cloudflare/cloudflared/releases/latest/download/$ASSET" -o "$BIN/cloudflared"
  chmod +x "$BIN/cloudflared"
fi

CF="$(command -v cloudflared || echo "$BIN/cloudflared")"

if ! curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1; then
  echo "Starting AuditLift on port ${PORT}…"
  (cd "$ROOT" && nohup python3 -m auditlift serve --host 127.0.0.1 --port "$PORT" \
      --out reports --brand brand.json > "$ROOT/reports/server.log" 2>&1 &)
  for _ in $(seq 1 30); do
    sleep 1
    curl -fsS "http://127.0.0.1:${PORT}/health" >/dev/null 2>&1 && break
  done
fi

echo
echo "Starting public tunnel. Share the https://*.trycloudflare.com URL."
echo "Keep this terminal open. Ctrl+C stops the tunnel (the app keeps running)."
echo
# HTTP/2 is more reliable than QUIC on restrictive networks. Override with CF_PROTOCOL=quic.
PROTOCOL="${CF_PROTOCOL:-http2}"
exec "$CF" tunnel --url "http://127.0.0.1:${PORT}" --no-autoupdate --protocol "$PROTOCOL"
