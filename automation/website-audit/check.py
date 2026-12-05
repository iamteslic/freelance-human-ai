#!/usr/bin/env python3
"""Пилот: базовый технический аудит сайта без внешних сервисов."""
from __future__ import annotations
import json, re, sys, time
from datetime import datetime
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (compatible; Site-Audit-Check/1.0; +https://example.com)"

def check(url: str) -> dict:
    t0 = time.time()
    r = requests.get(url, headers={"User-Agent": UA}, timeout=20, allow_redirects=True)
    elapsed = round((time.time() - t0) * 1000)
    soup = BeautifulSoup(r.text, "lxml")
    title = (soup.title.string or "").strip() if soup.title and soup.title.string else ""
    desc_tag = soup.find("meta", attrs={"name": "description"})
    desc = (desc_tag.get("content") or "").strip() if desc_tag else ""
    h1 = [h.get_text(" ", strip=True) for h in soup.find_all("h1")]
    canonical = soup.find("link", rel="canonical")
    canonical = canonical.get("href") if canonical else ""
    robots_meta = soup.find("meta", attrs={"name": "robots"})
    robots_meta = robots_meta.get("content") if robots_meta else ""
    images = soup.find_all("img")
    no_alt = [img.get("src", "") for img in images if not img.get("alt")]
    links = [a.get("href") for a in soup.find_all("a", href=True)]
    jsonld = [s.get_text(strip=True) for s in soup.find_all("script", type="application/ld+json")]
    schema_types = []
    for raw in jsonld:
        try:
            data = json.loads(raw)
            items = data if isinstance(data, list) else [data]
            for item in items:
                if isinstance(item, dict):
                    t = item.get("@type")
                    if isinstance(t, list): schema_types.extend(t)
                    elif t: schema_types.append(t)
        except Exception:
            pass
    base = f"{urlparse(r.url).scheme}://{urlparse(r.url).netloc}"
    robots = requests.get(urljoin(base, "/robots.txt"), headers={"User-Agent": UA}, timeout=15)
    robots_text = robots.text if robots.status_code == 200 else ""
    sitemap = "sitemap" in robots_text.lower()
    headers = {k.lower(): v for k, v in r.headers.items()}
    checks = []
    def add(name, ok, weight, detail, fix):
        checks.append({"name": name, "ok": bool(ok), "weight": weight, "detail": detail, "fix": fix})
    add("HTTPS", r.url.startswith("https://"), 10, r.url, "Настроить HTTPS и редирект с HTTP.")
    add("Title", 10 <= len(title) <= 70, 8, f"{len(title)} символов: {title[:80]}", "Сделать title 10–70 символов.")
    add("Meta description", 50 <= len(desc) <= 170, 7, f"{len(desc)} символов", "Написать description 50–170 символов.")
    add("Один H1", len(h1) == 1, 8, f"Найдено: {len(h1)}", "Оставить один H1 на страницу.")
    add("Canonical", bool(canonical), 5, canonical or "нет", "Добавить canonical на ключевые страницы.")
    add("Robots meta", "noindex" not in (robots_meta or "").lower(), 5, robots_meta or "нет", "Проверить, что важные страницы не закрыты noindex.")
    add("Sitemap в robots.txt", sitemap, 4, "есть" if sitemap else "нет", "Добавить Sitemap: в robots.txt.")
    add("Schema.org", bool(schema_types), 6, ", ".join(sorted(set(schema_types)))[:120] or "нет", "Добавить JSON-LD Organization/WebSite.")
    add("Alt у картинок", len(no_alt) == 0, 8, f"Без alt: {len(no_alt)}", "Добавить alt или alt=\"\" для декоративных.")
    add("CSP", bool(headers.get("content-security-policy")), 6, "есть" if headers.get("content-security-policy") else "нет", "Добавить Content-Security-Policy.")
    add("HSTS", bool(headers.get("strict-transport-security")), 6, "есть" if headers.get("strict-transport-security") else "нет", "Добавить HSTS.")
    add("X-Content-Type-Options", headers.get("x-content-type-options", "").lower() == "nosniff", 4, headers.get("x-content-type-options", "нет"), "Добавить nosniff.")
    add("Скорость ответа", elapsed < 1500, 6, f"{elapsed} мс", "Ускорить TTFB/хостинг.")
    total = sum(c["weight"] for c in checks); got = sum(c["weight"] for c in checks if c["ok"])
    score = round(100 * got / total) if total else 0
    return {"url": r.url, "status": r.status_code, "checked_at": datetime.now().isoformat(timespec="seconds"), "score": score, "checks": checks, "title": title, "description": desc, "h1": h1, "canonical": canonical, "schema_types": sorted(set(schema_types)), "no_alt": len(no_alt), "links": len(links), "ttfb_ms": elapsed}

def html_report(d: dict) -> str:
    rows = "".join(f"<tr><td>{c['name']}</td><td class='{'ok' if c['ok'] else 'bad'}'>{'OK' if c['ok'] else 'Нет'}</td><td>{c['detail']}</td><td>{c['fix']}</td></tr>" for c in d["checks"])
    color = "#0FA36B" if d["score"] >= 80 else "#E9A23B" if d["score"] >= 50 else "#E5484D"
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><title>Аудит — {d['url']}</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1100px;margin:30px auto;padding:0 20px;color:#13233d}}h1{{font-size:32px}} .score{{font-size:64px;font-weight:800;color:{color}}}.sub{{color:#61748f}}table{{width:100%;border-collapse:collapse;margin-top:24px}}th,td{{padding:10px;border-bottom:1px solid #e2e8f0;text-align:left;vertical-align:top}}th{{background:#f6f8fc}}.ok{{color:#0B7A50;font-weight:700}}.bad{{color:#C0353A;font-weight:700}}</style>
<h1>Технический аудит сайта</h1><p class="sub">{d['url']} • проверено {d['checked_at']}</p><div class="score">{d['score']}<span style="font-size:20px;color:#61748f"> / 100</span></div>
<table><tr><th>Проверка</th><th>Статус</th><th>Факт</th><th>Что сделать</th></tr>{rows}</table>
<p class="sub">Демонстрационный отчёт. Проверка только главной страницы.</p></html>"""

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    out = sys.argv[2] if len(sys.argv) > 2 else "out/report.json"
    import os
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    data = check(target)
    open(out, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2))
    open(out.replace(".json", ".html"), "w", encoding="utf-8").write(html_report(data))
    print(json.dumps({"score": data["score"], "out": out}, ensure_ascii=False))
