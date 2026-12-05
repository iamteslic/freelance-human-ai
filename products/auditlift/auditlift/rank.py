"""Local market ranking: audit a category in a city and rank AI readiness."""
from __future__ import annotations

import csv
import html
import os
import time
from typing import Dict, List

from .config import AuditOptions, Brand
from .engine import audit, slug
from .leads import Lead, enrich, find, save


def run_rank(
    place: str,
    category: str,
    brand: Brand,
    out: str,
    limit: int = 25,
    enrich_n: int = 0,
    pages: int = 1,
    progress=None,
) -> Dict[str, object]:
    leads = find(place, category, limit=limit)
    if enrich_n:
        enrich(leads, limit=enrich_n)
    rows: List[dict] = []
    for i, lead in enumerate(leads, 1):
        if not lead.website:
            continue
        if progress:
            progress(f"[{i}/{len(leads)}] {lead.website}")
        opts = AuditOptions(
            max_pages=pages, pdf=False, formats="json", charts=False, fixpack=False,
            output_dir=os.path.join(out, "rank-reports"), delay=0.2, timeout=10,
            connect_timeout=5, max_links_to_check=0, max_resource_checks=5,
        )
        try:
            res, _ = audit(lead.website, opts, brand, None)
            if not res.final_url or not any(p.ok for p in res.pages):
                continue
            rows.append({
                "name": lead.name,
                "url": res.final_url,
                "phone": lead.phone,
                "email": lead.email,
                "score": res.overall,
                "grade": res.grade,
                "ai": next((c.score for c in res.categories if c.key == "ai"), 0),
                "seo": next((c.score for c in res.categories if c.key == "seo"), 0),
                "security": next((c.score for c in res.categories if c.key == "security"), 0),
                "content": next((c.score for c in res.categories if c.key == "content"), 0),
            })
        except Exception:
            continue
    rows.sort(key=lambda r: (-r["score"], -r["ai"]))
    for i, row in enumerate(rows, 1):
        row["rank"] = i
    base = os.path.join(out, f"rank-{slug(category)}-{slug(place)}-{time.strftime('%Y%m%d')}")
    os.makedirs(out, exist_ok=True)
    if rows:
        with open(base + ".csv", "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    with open(base + ".html", "w", encoding="utf-8") as fh:
        fh.write(render_rank(place, category, rows, brand))
    return {"rows": rows, "csv": base + ".csv", "html": base + ".html"}


def render_rank(place: str, category: str, rows: List[dict], brand: Brand) -> str:
    n = len(rows)
    avg = sum(r["score"] for r in rows) / n if n else 0
    avg_ai = sum(r["ai"] for r in rows) / n if n else 0
    body = ""
    for r in rows:
        color = "#0FA36B" if r["score"] >= 80 else "#2F6FE0" if r["score"] >= 65 else "#E9A23B" if r["score"] >= 50 else "#E5484D"
        body += f"""
        <tr>
          <td class="rank">#{r['rank']}</td>
          <td><b>{html.escape(r['name'])}</b><div class="muted">{html.escape(r['url'])}</div></td>
          <td class="num" style="color:{color}">{r['score']:.0f}</td>
          <td>{html.escape(r['grade'])}</td>
          <td class="num">{r['ai']:.0f}</td>
          <td class="num">{r['seo']:.0f}</td>
          <td class="num">{r['security']:.0f}</td>
          <td class="num">{r['content']:.0f}</td>
        </tr>"""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(category.title())} AI-readiness ranking — {html.escape(place)}</title>
<style>
body{{margin:0;background:#F6F8FC;color:#0B1B33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}}
.wrap{{max-width:1000px;margin:0 auto;padding:40px 24px}}
.eyebrow{{font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:{brand.color}}}
h1{{font-size:34px;letter-spacing:-.03em;margin:8px 0}}
.sub{{color:#63748C;max-width:700px}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:24px 0}}
.kpi{{background:#fff;border:1px solid #E4E9F1;border-radius:12px;padding:16px}}
.kpi b{{display:block;font-size:28px}} .kpi span{{font-size:11px;color:#63748C;text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #E4E9F1;border-radius:12px;overflow:hidden}}
th{{background:#0B1B33;color:#fff;font-size:11px;text-transform:uppercase;letter-spacing:.06em;text-align:left;padding:10px}}
td{{padding:10px;border-bottom:1px solid #E4E9F1;font-size:13px;vertical-align:top}}
tr:last-child td{{border-bottom:0}}
.num{{font-variant-numeric:tabular-nums;font-weight:700;text-align:center}}
.rank{{font-weight:800;color:#63748C}}
.muted{{color:#7A8AA0;font-size:11px}}
.note{{margin-top:20px;font-size:11.5px;color:#7A8AA0}}
</style></head><body><div class="wrap">
<div class="eyebrow">Local AI-readiness ranking · {html.escape(place)}</div>
<h1>{html.escape(category.title())} websites, ranked</h1>
<p class="sub">Same engine and thresholds as a paid audit. One page per site. A higher score means the
business is easier for search engines and AI assistants to understand, trust and cite.</p>
<div class="kpis">
  <div class="kpi"><b>{n}</b><span>Sites ranked</span></div>
  <div class="kpi"><b>{avg:.0f}</b><span>Average score</span></div>
  <div class="kpi"><b>{avg_ai:.0f}</b><span>Average AI readiness</span></div>
</div>
<table>
<thead><tr><th>Rank</th><th>Business</th><th>Overall</th><th>Grade</th><th>AI</th><th>SEO</th><th>Security</th><th>Content</th></tr></thead>
<tbody>{body or '<tr><td colspan="8">No sites could be analysed.</td></tr>'}</tbody>
</table>
<p class="note">Generated by {html.escape(brand.name)}. Business locations © OpenStreetMap contributors (ODbL).
Scores reflect the public website at the time of the audit; sites change. This is a diagnostic, not a legal or financial rating.</p>
</div></body></html>"""
