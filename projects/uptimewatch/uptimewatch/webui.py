"""Minimal dashboard server for UptimeWatch."""
from __future__ import annotations

import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import db
from .checker import check
from .report import render


class Handler(BaseHTTPRequestHandler):
    server_version = "UptimeWatch/0.1"

    def log_message(self, *a):
        if os.environ.get("UPTIMEWATCH_VERBOSE"):
            super().log_message(*a)

    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, code, data):
        self._send(code, json.dumps(data), "application/json")

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path in ("/", "/index.html"):
            return self._send(200, render(self.server.db_path, days=self.server.days))
        if path == "/health":
            return self._json(200, {"ok": True})
        return self._send(404, "<h1>Not found</h1>")

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw or b"{}")
        except Exception:
            return self._json(400, {"error": "invalid json"})
        con = db.connect(self.server.db_path)
        if path == "/api/check":
            monitors = db.list_monitors(con)
            results = []
            for m in monitors:
                r = check(m["url"], previous_hash=db.last_hash(con, m["id"]))
                db.record(con, m["id"], r)
                results.append({"url": m["url"], "ok": r.ok, "status": r.status, "ms": r.ms,
                                "ssl_days": r.ssl_days, "error": r.error})
            return self._json(200, {"checked": len(results), "results": results})
        if path == "/api/add":
            url = str(data.get("url", "")).strip()
            if not url.startswith(("http://", "https://")):
                return self._json(400, {"error": "url must start with http:// or https://"})
            mid = db.add(con, url, str(data.get("name", "")), str(data.get("email", "")))
            return self._json(200, {"id": mid})
        return self._json(404, {"error": "not found"})


def serve(host="127.0.0.1", port=8091, db_path="uptime.db", out="reports", days=30):
    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.db_path = db_path
    httpd.days = days
    print(f"  UptimeWatch at http://{host}:{port}")
    print(f"  DB: {os.path.abspath(db_path)}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
        httpd.server_close()
