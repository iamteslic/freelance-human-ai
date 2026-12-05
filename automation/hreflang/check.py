#!/usr/bin/env python3
"""Пилот: проверка hreflang для мультиязычных сайтов."""
from __future__ import annotations
import json, re, sys
from datetime import datetime
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (compatible; Hreflang-Check/1.0; +https://kwork.ru)"


def extract(html: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    links = []
    for tag in soup.find_all("link", href=True):
        rel = " ".join(tag.get("rel", [])).lower()
        if "alternate" in rel and tag.get("hreflang"):
            links.append({"hreflang": tag.get("hreflang").strip(), "href": tag.get("href").strip()})
    canonical = soup.find("link", rel="canonical")
    return {"hreflang": links, "canonical": canonical.get("href") if canonical else ""}


def check_pages(pages: dict[str, str], original: str) -> dict:
    data = {u: extract(h) for u, h in pages.items()}
    findings = []
    by_url = {u: set(x["href"] for x in d["hreflang"]) for u, d in data.items()}
    for u, d in data.items():
        if not d["hreflang"]:
            findings.append({"page": u, "type": "нет hreflang", "detail": "На странице нет alternate hreflang.", "fix": "Добавить набор hreflang для всех языковых версий."})
            continue
        if not any(x["hreflang"].lower() == "x-default" for x in d["hreflang"]):
            findings.append({"page": u, "type": "нет x-default", "detail": "Не указана версия по умолчанию.", "fix": "Добавить hreflang=\"x-default\" на универсальную версию."})
        for x in d["hreflang"]:
            target = x["href"]
            if target not in pages:
                findings.append({"page": u, "type": "битая ссылка hreflang", "detail": f"{x['hreflang']} → {target} не проверена", "fix": "Проверить доступность URL."})
                continue
            back = any(y["href"] == u for y in data[target]["hreflang"])
            if not back:
                findings.append({"page": u, "type": "нет обратной ссылки", "detail": f"{u} → {target}, но {target} не ссылается обратно.", "fix": "Добавить взаимные hreflang-ссылки."})
            if data[target]["canonical"] and data[target]["canonical"] != target:
                findings.append({"page": target, "type": "canonical конфликтует", "detail": f"canonical={data[target]['canonical']}", "fix": "Canonical должен указывать на саму языковую версию."})
    # duplicate language codes
    for u, d in data.items():
        codes = [x["hreflang"].lower() for x in d["hreflang"]]
        dup = sorted({c for c in codes if codes.count(c) > 1})
        if dup:
            findings.append({"page": u, "type": "дубли hreflang", "detail": ", ".join(dup), "fix": "Оставить один URL на каждый язык."})
    score = max(0, 100 - len(findings) * 12)
    return {"original": original, "checked_at": datetime.now().isoformat(timespec="seconds"), "pages": data, "findings": findings, "score": score}


def fetch_pages(original: str) -> dict[str, str]:
    r = requests.get(original, headers={"User-Agent": UA}, timeout=20)
    soup = BeautifulSoup(r.text, "lxml")
    pages = {original: r.text}
    for tag in soup.find_all("link", href=True):
        if "alternate" in " ".join(tag.get("rel", [])).lower() and tag.get("hreflang"):
            u = urljoin(original, tag.get("href"))
            if u not in pages:
                try:
                    rr = requests.get(u, headers={"User-Agent": UA}, timeout=20)
                    pages[u] = rr.text
                except Exception:
                    pages[u] = ""
    return pages


def html_report(d: dict) -> str:
    rows = "".join(f"<tr><td>{f['page']}</td><td>{f['type']}</td><td>{f['detail']}</td><td>{f['fix']}</td></tr>" for f in d["findings"])
    color = "#0FA36B" if d["score"] >= 80 else "#E9A23B" if d["score"] >= 50 else "#E5484D"
    pages = "".join(f"<li><code>{p}</code> — {len(v['hreflang'])} hreflang, canonical: {v['canonical'] or 'нет'}</li>" for p, v in d["pages"].items())
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><title>Hreflang — {d['original']}</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1100px;margin:30px auto;padding:0 20px;color:#13233d}}
h1{{font-size:32px;margin:0 0 6px}} .sub{{color:#61748f}} .score{{font-size:64px;font-weight:800;color:{color}}}
table{{width:100%;border-collapse:collapse;margin-top:24px}} th,td{{padding:10px;border-bottom:1px solid #e2e8f0;text-align:left;vertical-align:top}} th{{background:#f6f8fc}}
code{{background:#f1f4f9;padding:1px 5px;border-radius:4px}}</style>
<h1>Проверка hreflang</h1><p class="sub">{d['original']} • проверено {d['checked_at']}</p>
<div class="score">{d['score']}<span style="font-size:20px;color:#61748f"> / 100</span></div>
<h2>Страницы</h2><ul>{pages}</ul>
<h2>Находки</h2><table><tr><th>Страница</th><th>Проблема</th><th>Детали</th><th>Что сделать</th></tr>{rows or '<tr><td colspan=4>Проблем не найдено.</td></tr>'}</table>
<p class="sub">Демонстрационный отчёт. Проверка статическая, без Google Search Console.</p></html>"""


if __name__ == "__main__":
    import os
    original = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    out = sys.argv[2] if len(sys.argv) > 2 else "out/report.json"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if original.startswith("fixture:"):
        # synthetic demo with a deliberate missing return link and missing x-default
        pages = {
            "https://demo-company.ru/": '<link rel="alternate" hreflang="ru" href="https://demo-company.ru/"><link rel="alternate" hreflang="en" href="https://demo-company.ru/en/"><link rel="canonical" href="https://demo-company.ru/">',
            "https://demo-company.ru/en/": '<link rel="alternate" hreflang="ru" href="https://demo-company.ru/"><link rel="alternate" hreflang="en" href="https://demo-company.ru/en/"><link rel="canonical" href="https://demo-company.ru/en/">',
            "https://demo-company.ru/de/": '<link rel="alternate" hreflang="de" href="https://demo-company.ru/de/"><link rel="canonical" href="https://demo-company.ru/">',
        }
        data = check_pages(pages, "fixture:demo-company.ru")
    else:
        data = check_pages(fetch_pages(original), original)
    with open(out, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)
    html_path = out.replace(".json", ".html")
    with open(html_path, "w", encoding="utf-8") as f: f.write(html_report(data))
    print(json.dumps({"score": data["score"], "findings": len(data["findings"]), "json": out, "html": html_path}, ensure_ascii=False))
