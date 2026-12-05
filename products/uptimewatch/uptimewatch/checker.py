"""HTTP, TLS and content checks for UptimeWatch."""
from __future__ import annotations

import hashlib
import socket
import ssl
import time
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional

import requests

UA = "UptimeWatch/0.1 (+https://uptimewatch.example)"


@dataclass
class CheckResult:
    url: str
    final_url: str = ""
    ok: bool = False
    status: int = 0
    ms: int = 0
    ssl_days: Optional[int] = None
    ssl_error: str = ""
    error: str = ""
    content_hash: str = ""
    changed: bool = False
    checked_at: str = ""


def tls_days(host: str, port: int = 443, timeout: float = 8.0) -> tuple[Optional[int], str]:
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                not_after = cert.get("notAfter", "")
                exp = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                return (exp - datetime.now(timezone.utc)).days, ""
    except Exception as exc:
        return None, f"{type(exc).__name__}: {exc}"[:160]


def check(url: str, previous_hash: str = "", timeout: float = 15.0) -> CheckResult:
    result = CheckResult(url=url, checked_at=datetime.now(timezone.utc).isoformat())
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http", "https"):
        result.error = "unsupported scheme"
        return result
    if parsed.scheme == "https" and parsed.hostname:
        result.ssl_days, result.ssl_error = tls_days(parsed.hostname)
    t0 = time.monotonic()
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": UA}, allow_redirects=True)
        result.ms = int((time.monotonic() - t0) * 1000)
        result.status = resp.status_code
        result.final_url = resp.url
        result.ok = 200 <= resp.status_code < 400
        body = resp.content[:250_000]
        result.content_hash = hashlib.sha256(body).hexdigest()
        if previous_hash and result.content_hash and result.content_hash != previous_hash:
            result.changed = True
    except requests.exceptions.RequestException as exc:
        result.ms = int((time.monotonic() - t0) * 1000)
        result.error = f"{type(exc).__name__}: {exc}"[:180]
        result.ok = False
    return result
