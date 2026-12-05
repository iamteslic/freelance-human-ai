#!/usr/bin/env python3
"""Пилот: проверка готовности сайта к AI-поиску (ChatGPT, Perplexity, llms.txt)."""
from __future__ import annotations
import json, re, sys
from datetime import datetime
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (compatible; AI-Visibility-Check/1.0; +https://kwork.ru)"
AI_BOTS = ["GPTBot", "ChatGPT-User", "OAI-SearchBot", "PerplexityBot", "Google-Extended", "ClaudeBot", "anthropic-ai", "CCBot", "Bytespider"]
TIMEOUT = 20


def get(url):
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=True)
        return r
    except Exception as e:
        return None


def check(url: str) -> dict:
    base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
    r = get(url)
    if not r or r.status_code >= 400:
        raise SystemExit(f"Не удалось открыть {url}")
    soup = BeautifulSoup(r.text, "lxml")
    title = (soup.title.string or "").strip() if soup.title and soup.title.string else ""
    desc = soup.find("meta", attrs={"name": "description"})
    desc = (desc.get("content") or "").strip() if desc else ""
    h1s = [h.get_text(" ", strip=True) for h in soup.find_all("h1")]
    text = soup.get_text(" ", strip=True)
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

    robots = get(urljoin(base, "/robots.txt"))
    robots_text = robots.text if robots and robots.status_code == 200 else ""
    bot_rules = {}
    current = []
    for line in robots_text.splitlines():
        line = line.split("#")[0].strip()
        if not line or ":" not in line: continue
        k, v = line.split(":", 1); k = k.strip().lower(); v = v.strip()
        if k == "user-agent": current.append(v)
        elif k == "disallow" and any(b.lower() in [c.lower() for c in current] for b in AI_BOTS):
            for c in current:
                if c.lower() in [b.lower() for b in AI_BOTS]:
                    bot_rules.setdefault(c, []).append(v)
        elif k == "allow" and any(b.lower() in [c.lower() for c in current] for b in AI_BOTS):
            for c in current:
                if c.lower() in [b.lower() for b in AI_BOTS]:
                    bot_rules.setdefault(c, []).append("ALLOW " + v)
    blocked = [b for b, rules in bot_rules.items() if any(r == "/" for r in rules)]

    llms = get(urljoin(base, "/llms.txt"))
    llms_text = llms.text if llms and llms.status_code == 200 else ""

    faq_like = bool(soup.find("details")) or bool(re.search(r"(?i)(вопрос|ответ|faq|частые вопросы)", text[:20000]))
    faq_schema = "FAQPage" in schema_types

    checks = []
    def add(name, ok, weight, detail, fix):
        checks.append({"name": name, "ok": bool(ok), "weight": weight, "detail": detail, "fix": fix})

    add("Title страницы", bool(title), 4, title or "не найден", "Добавить уникальный title с услугой и выгодой.")
    add("Meta description", bool(desc), 4, desc[:140] or "не найдена", "Написать description 120–155 символов.")
    add("Один H1", len(h1s) == 1, 5, f"Найдено H1: {len(h1s)}", "Оставить один H1 на страницу.")
    add("Достаточно текста", len(text) >= 1500, 6, f"{len(text)} символов", "Добавить содержательный текст и ответы на вопросы.")
    add("FAQ на странице", faq_like or faq_schema, 5, "есть" if (faq_like or faq_schema) else "нет", "Добавить блок «Частые вопросы» и FAQPage-разметку.")
    add("Schema.org", bool(schema_types), 6, ", ".join(sorted(set(schema_types)))[:160] or "нет", "Добавить JSON-LD Organization, WebSite, FAQPage.")
    add("llms.txt", bool(llms_text), 8, "есть" if llms_text else "нет", "Создать /llms.txt с описанием сайта и ключевых страниц.")
    add("AI-краулеры не заблокированы", not blocked, 8, ", ".join(blocked) if blocked else "доступ открыт", "Разрешить GPTBot, OAI-SearchBot, PerplexityBot в robots.txt.")
    add("Sitemap в robots.txt", "sitemap" in robots_text.lower(), 3, "есть" if "sitemap" in robots_text.lower() else "нет", "Добавить Sitemap: в robots.txt.")
    add("Внутренние ссылки", len(links) >= 10, 3, f"{len(links)} ссылок", "Добавить ссылки на ключевые страницы и услуги.")

    total = sum(c["weight"] for c in checks)
    got = sum(c["weight"] for c in checks if c["ok"])
    score = round(100 * got / total) if total else 0

    if not llms_text:
        draft = [f"# {title or urlparse(base).netloc}", "", f"> {desc or 'Краткое описание сайта.'}", "", "## Основные страницы", ""]
        for a in soup.find_all("a", href=True)[:20]:
            href = urljoin(base, a["href"])
            label = a.get_text(" ", strip=True)
            if label and urlparse(href).netloc == urlparse(base).netloc:
                draft.append(f"- [{label}]({href})")
        llms_text = "\n".join(draft) + "\n"

    return {
        "url": url,
        "checked_at": datetime.now().isoformat(timespec="seconds"),
        "score": score,
        "checks": checks,
        "blocked_bots": blocked,
        "bot_rules": bot_rules,
        "schema_types": sorted(set(schema_types)),
        "llms_found": bool(llms_text and llms and llms.status_code == 200),
        "llms_draft": llms_text,
        "title": title,
        "description": desc,
        "h1": h1s,
        "text_length": len(text),
        "links_count": len(links),
    }


def html_report(d: dict) -> str:
    rows = "".join(
        f"<tr><td>{c['name']}</td><td class='{'ok' if c['ok'] else 'bad'}'>{'OK' if c['ok'] else 'Нет'}</td><td>{c['detail']}</td><td>{c['fix']}</td></tr>"
        for c in d["checks"]
    )
    color = "#0FA36B" if d["score"] >= 80 else "#E9A23B" if d["score"] >= 50 else "#E5484D"
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><title>AI-видимость — {d['url']}</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1100px;margin:30px auto;padding:0 20px;color:#13233d}}
h1{{font-size:32px;margin:0 0 6px}} .sub{{color:#61748f}} .score{{font-size:64px;font-weight:800;color:{color}}}
table{{width:100%;border-collapse:collapse;margin-top:24px}} th,td{{padding:10px;border-bottom:1px solid #e2e8f0;text-align:left;vertical-align:top}}
th{{background:#f6f8fc}} .ok{{color:#0B7A50;font-weight:700}} .bad{{color:#C0353A;font-weight:700}}
pre{{background:#0f1b31;color:#e8eef9;padding:16px;border-radius:12px;overflow:auto}} .box{{background:#f6f8fc;border-left:4px solid #5B9DFF;padding:12px 16px;border-radius:8px}}</style>
<h1>Готовность сайта к AI-поиску</h1><p class="sub">{d['url']} • проверено {d['checked_at']}</p>
<div class="score">{d['score']}<span style="font-size:20px;color:#61748f"> / 100</span></div>
<div class="box"><b>Что это значит.</b> Оценка показывает, насколько сайт понятен AI-ассистентам и поисковым ботам. Это не гарантия упоминаний в ChatGPT, а техническая база для цитирования.</div>
<h2>Проверки</h2><table><tr><th>Проверка</th><th>Статус</th><th>Факт</th><th>Что сделать</th></tr>{rows}</table>
<h2>Черновик llms.txt</h2><pre>{d['llms_draft'].replace('&','&amp;').replace('<','&lt;')}</pre>
<p class="sub">Демонстрационный отчёт. Не является гарантией позиций в AI-поиске.</p></html>"""


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    data = check(target)
    out = sys.argv[2] if len(sys.argv) > 2 else "out/report.json"
    import os
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)
    html_path = out.replace(".json", ".html")
    with open(html_path, "w", encoding="utf-8") as f: f.write(html_report(data))
    print(json.dumps({"score": data["score"], "json": out, "html": html_path, "llms_found": data["llms_found"]}, ensure_ascii=False))
