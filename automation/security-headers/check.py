#!/usr/bin/env python3
"""Пилот: аудит заголовков безопасности сайта + готовые конфиги."""
from __future__ import annotations
import json, sys
from datetime import datetime
from urllib.parse import urlparse
import requests

UA = "Mozilla/5.0 (compatible; Security-Headers-Check/1.0; +https://kwork.ru)"


def check(url: str) -> dict:
    r = requests.get(url, headers={"User-Agent": UA}, timeout=20, allow_redirects=True)
    h = {k.lower(): v for k, v in r.headers.items()}
    checks = []
    def add(name, ok, weight, value, fix):
        checks.append({"name": name, "ok": bool(ok), "weight": weight, "value": value or "не найден", "fix": fix})

    csp = h.get("content-security-policy", "")
    csp_ok = bool(csp) and "unsafe-inline" not in csp and "unsafe-eval" not in csp
    add("Content-Security-Policy", csp_ok, 20, csp, "Включить CSP без unsafe-inline/unsafe-eval, начать с Report-Only.")

    hsts = h.get("strict-transport-security", "")
    import re
    m = re.search(r"max-age=(\d+)", hsts)
    hsts_ok = bool(m) and int(m.group(1)) >= 15552000
    add("Strict-Transport-Security", hsts_ok, 14, hsts, "Добавить HSTS max-age=31536000; includeSubDomains; preload.")

    xfo = h.get("x-frame-options", "")
    fa = "frame-ancestors" in csp
    add("Защита от встраивания", bool(xfo) or fa, 10, xfo or ("frame-ancestors" if fa else ""), "Добавить X-Frame-Options: SAMEORIGIN или frame-ancestors 'self'.")

    add("X-Content-Type-Options", h.get("x-content-type-options", "").lower() == "nosniff", 8, h.get("x-content-type-options", ""), "Добавить X-Content-Type-Options: nosniff.")
    add("Referrer-Policy", bool(h.get("referrer-policy")), 8, h.get("referrer-policy", ""), "Добавить Referrer-Policy: strict-origin-when-cross-origin.")
    add("Permissions-Policy", bool(h.get("permissions-policy")), 8, h.get("permissions-policy", ""), "Ограничить камеру, микрофон, геолокацию через Permissions-Policy.")
    add("Cross-Origin-Opener-Policy", bool(h.get("cross-origin-opener-policy")), 6, h.get("cross-origin-opener-policy", ""), "Добавить Cross-Origin-Opener-Policy: same-origin.")
    add("Cross-Origin-Resource-Policy", bool(h.get("cross-origin-resource-policy")), 6, h.get("cross-origin-resource-policy", ""), "Добавить Cross-Origin-Resource-Policy: same-origin.")
    add("HTTPS", r.url.startswith("https://"), 10, r.url, "Настроить HTTPS и redirect с HTTP.")

    total = sum(c["weight"] for c in checks)
    got = sum(c["weight"] for c in checks if c["ok"])
    score = round(100 * got / total) if total else 0
    return {
        "url": r.url,
        "status": r.status_code,
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "score": score,
        "headers": h,
        "checks": checks,
        "nginx": """add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Permissions-Policy "camera=(), microphone=(), geolocation=()" always;
add_header Content-Security-Policy "default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; script-src 'self'" always;""",
        "apache": """Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
Header always set X-Content-Type-Options "nosniff"
Header always set X-Frame-Options "SAMEORIGIN"
Header always set Referrer-Policy "strict-origin-when-cross-origin"
Header always set Permissions-Policy "camera=(), microphone=(), geolocation=()"
Header always set Content-Security-Policy "default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; script-src 'self'"
""",
    }


def html_report(d: dict) -> str:
    rows = "".join(
        f"<tr><td>{c['name']}</td><td class='{'ok' if c['ok'] else 'bad'}'>{'OK' if c['ok'] else 'Нет'}</td><td><code>{c['value'][:120]}</code></td><td>{c['fix']}</td></tr>"
        for c in d["checks"]
    )
    color = "#0FA36B" if d["score"] >= 80 else "#E9A23B" if d["score"] >= 50 else "#E5484D"
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><title>Заголовки безопасности — {d['url']}</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1150px;margin:30px auto;padding:0 20px;color:#13233d}}
h1{{font-size:32px;margin:0 0 6px}} .sub{{color:#61748f}} .score{{font-size:64px;font-weight:800;color:{color}}}
table{{width:100%;border-collapse:collapse;margin-top:24px}} th,td{{padding:10px;border-bottom:1px solid #e2e8f0;text-align:left;vertical-align:top}}
th{{background:#f6f8fc}} .ok{{color:#0B7A50;font-weight:700}} .bad{{color:#C0353A;font-weight:700}}
pre{{background:#0f1b31;color:#e8eef9;padding:16px;border-radius:12px;overflow:auto}} code{{font-size:13px}}</style>
<h1>Заголовки безопасности сайта</h1><p class="sub">{d['url']} • проверено {d['checked_at']}</p>
<div class="score">{d['score']}<span style="font-size:20px;color:#61748f"> / 100</span></div>
<h2>Проверки</h2><table><tr><th>Заголовок</th><th>Статус</th><th>Значение</th><th>Что сделать</th></tr>{rows}</table>
<h2>Готовый конфиг Nginx</h2><pre>{d['nginx'].replace('&','&amp;').replace('<','&lt;')}</pre>
<h2>Готовый конфиг Apache</h2><pre>{d['apache'].replace('&','&amp;').replace('<','&lt;')}</pre>
<p class="sub">Демонстрационный отчёт. Перед внедрением проверьте сайт на тестовом окружении.</p></html>"""


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    data = check(target)
    out = sys.argv[2] if len(sys.argv) > 2 else "out/report.json"
    import os
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)
    html_path = out.replace(".json", ".html")
    with open(html_path, "w", encoding="utf-8") as f: f.write(html_report(data))
    print(json.dumps({"score": data["score"], "json": out, "html": html_path}, ensure_ascii=False))
