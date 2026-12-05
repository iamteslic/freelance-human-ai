#!/usr/bin/env python3
"""Пилот: проверка почтовых DNS-записей домена через Google DNS-over-HTTPS."""
from __future__ import annotations
import json, sys
from datetime import datetime
import requests

DOH = "https://dns.google/resolve"


def dns(name: str, rtype: str) -> list[str]:
    try:
        r = requests.get(DOH, params={"name": name, "type": rtype}, timeout=15)
        data = r.json()
        out = []
        for ans in data.get("Answer", []):
            v = ans.get("data", "")
            if isinstance(v, str):
                out.append(v.strip('"'))
        return out
    except Exception:
        return []


def check(domain: str) -> dict:
    domain = domain.replace("https://", "").replace("http://", "").strip("/").split("/")[0]
    mx = dns(domain, "MX")
    txt = dns(domain, "TXT")
    spf = [x for x in txt if x.lower().startswith("v=spf1")]
    dmarc_txt = dns("_dmarc." + domain, "TXT")
    dmarc = [x for x in dmarc_txt if x.lower().startswith("v=dmarc1")]
    selectors = ["default", "google", "selector1", "selector2", "s1", "mail", "k1"]
    dkim = {}
    for sel in selectors:
        rec = dns(f"{sel}._domainkey.{domain}", "TXT")
        if any("p=" in x for x in rec):
            dkim[sel] = rec[0][:120]
    dbl = dns(domain + ".dbl.spamhaus.org", "A")
    listed = any(str(x).startswith("127.0.0.") for x in dbl)
    checks = []
    def add(name, ok, weight, detail, fix):
        checks.append({"name": name, "ok": bool(ok), "weight": weight, "detail": detail, "fix": fix})
    add("MX", bool(mx), 15, ", ".join(mx[:3]) or "не найдены", "Добавить MX-записи почтового сервиса.")
    add("SPF", bool(spf), 20, spf[0][:180] if spf else "не найден", "Добавить TXT v=spf1 с разрешёнными серверами.")
    add("DMARC", bool(dmarc), 20, dmarc[0][:180] if dmarc else "не найден", "Добавить _dmarc TXT v=DMARC1; p=none; rua=mailto:...")
    add("DKIM", bool(dkim), 20, ", ".join(dkim.keys()) if dkim else "не найден", "Опубликовать DKIM-селектор из почтового сервиса.")
    add("Чёрные списки", not listed, 15, "в списке" if listed else "чисто", "Отправить заявку на удаление из списка.")
    total = sum(c["weight"] for c in checks); got = sum(c["weight"] for c in checks if c["ok"])
    score = round(100 * got / total) if total else 0
    return {"domain": domain, "checked_at": datetime.now().isoformat(timespec="seconds"), "score": score, "mx": mx, "spf": spf, "dmarc": dmarc, "dkim": dkim, "blacklisted": listed, "checks": checks}


def html_report(d: dict) -> str:
    rows = "".join(f"<tr><td>{c['name']}</td><td class='{'ok' if c['ok'] else 'bad'}'>{'OK' if c['ok'] else 'Нет'}</td><td>{c['detail']}</td><td>{c['fix']}</td></tr>" for c in d["checks"])
    color = "#0FA36B" if d["score"] >= 80 else "#E9A23B" if d["score"] >= 50 else "#E5484D"
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><title>Почта домена — {d['domain']}</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1100px;margin:30px auto;padding:0 20px;color:#13233d}}h1{{font-size:32px}}.score{{font-size:64px;font-weight:800;color:{color}}}.sub{{color:#61748f}}table{{width:100%;border-collapse:collapse;margin-top:24px}}th,td{{padding:10px;border-bottom:1px solid #e2e8f0;text-align:left;vertical-align:top}}th{{background:#f6f8fc}}.ok{{color:#0B7A50;font-weight:700}}.bad{{color:#C0353A;font-weight:700}}</style>
<h1>Проверка почты домена</h1><p class="sub">{d['domain']} • проверено {d['checked_at']}</p><div class="score">{d['score']}<span style="font-size:20px;color:#61748f"> / 100</span></div>
<table><tr><th>Запись</th><th>Статус</th><th>Факт</th><th>Что сделать</th></tr>{rows}</table>
<p class="sub">Демонстрационный отчёт. Проверка по публичным DNS.</p></html>"""

if __name__ == "__main__":
    domain = sys.argv[1] if len(sys.argv) > 1 else "example.com"
    out = sys.argv[2] if len(sys.argv) > 2 else "out/report.json"
    import os
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    data = check(domain)
    open(out, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=2))
    open(out.replace(".json", ".html"), "w", encoding="utf-8").write(html_report(data))
    print(json.dumps({"score": data["score"], "spf": bool(data["spf"]), "dmarc": bool(data["dmarc"]), "dkim": bool(data["dkim"]), "out": out}, ensure_ascii=False))
