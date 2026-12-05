#!/usr/bin/env python3
"""Пилот: базовая статическая проверка доступности страницы по WCAG 2.2."""
from __future__ import annotations
import json, sys
from datetime import datetime
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (compatible; Accessibility-Check/1.0; +https://example.com)"


def check(url: str) -> dict:
    r = requests.get(url, headers={"User-Agent": UA}, timeout=20, allow_redirects=True)
    soup = BeautifulSoup(r.text, "lxml")
    html = soup.find("html")
    lang = html.get("lang") if html else ""
    title = soup.title.get_text(strip=True) if soup.title else ""
    h1 = soup.find_all("h1")
    images = soup.find_all("img")
    no_alt = [i for i in images if i.get("alt") is None]
    empty_alt = [i for i in images if i.get("alt") == ""]
    inputs = soup.find_all(["input", "select", "textarea"])
    unlabeled = []
    for el in inputs:
        if el.get("type") in ("hidden", "submit", "button", "reset"):
            continue
        id_ = el.get("id")
        has_label = bool(id_ and soup.find("label", attrs={"for": id_}))
        has_aria = bool(el.get("aria-label") or el.get("aria-labelledby"))
        if not (has_label or has_aria):
            unlabeled.append(el.name)
    buttons = soup.find_all("button")
    empty_buttons = [b for b in buttons if not b.get_text(strip=True) and not b.get("aria-label")]
    links = soup.find_all("a", href=True)
    empty_links = [a for a in links if not a.get_text(strip=True) and not a.get("aria-label")]
    iframes = soup.find_all("iframe")
    no_iframe_title = [i for i in iframes if not i.get("title")]
    landmarks = {tag: bool(soup.find(tag)) for tag in ("header", "nav", "main", "footer")}
    checks = []
    def add(name, ok, weight, detail, fix):
        checks.append({"name": name, "ok": bool(ok), "weight": weight, "detail": detail, "fix": fix})
    add("Язык страницы", bool(lang), 8, lang or "не указан", "Добавить lang в <html>.")
    add("Title", bool(title), 6, title[:80] or "нет", "Добавить понятный title.")
    add("Один H1", len(h1) == 1, 10, f"Найдено: {len(h1)}", "Оставить один H1.")
    add("Alt у картинок", len(no_alt) == 0, 12, f"Без alt: {len(no_alt)}", "Добавить alt или alt=\"\" для декоративных.")
    add("Подписи полей", len(unlabeled) == 0, 12, f"Без подписи: {len(unlabeled)}", "Связать label с input.")
    add("Текст кнопок", len(empty_buttons) == 0, 8, f"Пустых кнопок: {len(empty_buttons)}", "Добавить текст или aria-label.")
    add("Текст ссылок", len(empty_links) == 0, 8, f"Пустых ссылок: {len(empty_links)}", "Добавить текст или aria-label.")
    add("Title у iframe", len(no_iframe_title) == 0, 6, f"Без title: {len(no_iframe_title)}", "Добавить title к iframe.")
    add("Ориентиры", landmarks["main"] and landmarks["nav"], 8, ", ".join(k for k, v in landmarks.items() if v) or "нет", "Добавить main и nav.")
    add("Ссылка «к содержимому»", bool(soup.find("a", href=re.compile(r"^#"))), 4, "есть" if soup.find("a", href=re.compile(r"^#")) else "нет", "Добавить skip-link.")
    total = sum(c["weight"] for c in checks); got = sum(c["weight"] for c in checks if c["ok"])
    score = round(100 * got / total) if total else 0
    return {"url": r.url, "checked_at": datetime.now().isoformat(timespec="seconds"), "score": score, "checks": checks, "lang": lang, "title": title, "h1_count": len(h1), "images": len(images), "no_alt": len(no_alt), "empty_alt": len(empty_alt), "unlabeled_inputs": len(unlabeled), "empty_buttons": len(empty_buttons), "empty_links": len(empty_links), "iframes_without_title": len(no_iframe_title)}

import re

def html_report(d: dict) -> str:
    rows = "".join(f"<tr><td>{c['name']}</td><td class='{'ok' if c['ok'] else 'bad'}'>{'OK' if c['ok'] else 'Нет'}</td><td>{c['detail']}</td><td>{c['fix']}</td></tr>" for c in d["checks"])
    color = "#0FA36B" if d["score"] >= 80 else "#E9A23B" if d["score"] >= 50 else "#E5484D"
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><title>Доступность — {d['url']}</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1100px;margin:30px auto;padding:0 20px;color:#13233d}}h1{{font-size:32px}}.score{{font-size:64px;font-weight:800;color:{color}}}.sub{{color:#61748f}}table{{width:100%;border-collapse:collapse;margin-top:24px}}th,td{{padding:10px;border-bottom:1px solid #e2e8f0;text-align:left;vertical-align:top}}th{{background:#f6f8fc}}.ok{{color:#0B7A50;font-weight:700}}.bad{{color:#C0353A;font-weight:700}}</style>
<h1>Доступность сайта</h1><p class="sub">{d['url']} • проверено {d['checked_at']}</p><div class="score">{d['score']}<span style="font-size:20px;color:#61748f"> / 100</span></div>
<table><tr><th>Проверка</th><th>Статус</th><th>Факт</th><th>Что сделать</th></tr>{rows}</table>
<p class="sub">Демонстрационный отчёт. Статическая проверка, не сертификация.</p></html>"""

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    out = sys.argv[2] if len(sys.argv) > 2 else "out/report.json"
    import os
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    data = check(target)
    open(out, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2))
    open(out.replace(".json", ".html"), "w", encoding="utf-8").write(html_report(data))
    print(json.dumps({"score": data["score"], "out": out}, ensure_ascii=False))
