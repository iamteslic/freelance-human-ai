"""Self-contained HTML report."""
from __future__ import annotations

import base64
import html
import os
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional

from ..models import AuditResult, Check
from ..score import exec_summary, headline, projected, projected_categories, roadmap


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def _b64(path: Optional[str]) -> str:
    if not path or not os.path.exists(path):
        return ""
    with open(path, "rb") as fh:
        return "data:image/png;base64," + base64.b64encode(fh.read()).decode()


STATUS_CLASS = {"pass": "pass", "warn": "warn", "fail": "fail", "info": "info"}
STATUS_TEXT = {"pass": "Pass", "warn": "Warning", "fail": "Fix", "info": "Info"}


def _badge(status: str) -> str:
    return f'<span class="badge {STATUS_CLASS.get(status, "info")}">{STATUS_TEXT.get(status, status)}</span>'


def _score_class(score: float) -> str:
    if score >= 80:
        return "good"
    if score >= 65:
        return "ok"
    if score >= 50:
        return "meh"
    return "bad"


def _counts(result: AuditResult) -> Dict[str, int]:
    out = {"pass": 0, "warn": 0, "fail": 0, "info": 0}
    for c in result.checks:
        out[c.status] = out.get(c.status, 0) + 1
    return out


def render(
    result: AuditResult,
    brand,
    opts,
    charts: Dict[str, str],
    fixpack: Dict[str, str],
    history: Optional[List[tuple]] = None,
    previous: Optional[Dict[str, object]] = None,
) -> str:
    now = datetime.now().astimezone()
    date_str = now.strftime("%d %B %Y")
    domain = re.sub(r"^https?://", "", (result.final_url or result.target)).split("/")[0]
    counts = _counts(result)
    fails = [c for c in result.checks if c.status == "fail"]
    warns = [c for c in result.checks if c.status == "warn"]
    paras = exec_summary(result, brand)
    qw = result.quick_wins[:6]
    roadmap_data = roadmap(result)
    prepared_for = opts.company or "Website owner"
    accent = brand.color or "#1F5EFF"
    ink = brand.ink or "#0B1B33"
    good = "#0FA36B"
    bad = "#E5484D"
    meh = "#E9A23B"

    cover_chart = _b64(charts.get("gauge_dark") or charts.get("gauge"))
    bars_chart = _b64(charts.get("bars"))
    matrix_chart = _b64(charts.get("matrix"))
    hist_chart = _b64(charts.get("history")) if history else ""

    def check_card(c: Check, i: int) -> str:
        detail = ""
        if c.details:
            detail = "<ul class='detail-list'>" + "".join(f"<li>{esc(d)}</li>" for d in c.details) + "</ul>"
        snippet = ""
        if c.snippet:
            snippet = (
                f"<div class='snippet'><div class='snippet-head'><span>Copy-paste fix</span>"
                f"<button class='copy' data-copy='{esc(c.snippet)}'>Copy</button></div>"
                f"<pre><code>{esc(c.snippet)}</code></pre></div>"
            )
        return f"""
        <article class="check {c.status}" data-status="{c.status}" id="{esc(c.id)}">
          <div class="check-top">
            <div class="check-title"><span class="num">{i:02d}</span><h4>{esc(c.title)}</h4></div>
            {_badge(c.status)}
          </div>
          <p class="evidence">{esc(c.evidence)}</p>
          {detail}
          <div class="check-grid">
            <div><h5>Why it matters</h5><p>{esc(c.why)}</p></div>
            <div><h5>What to do</h5><p>{esc(c.fix)}</p></div>
          </div>
          <div class="chips">
            <span class="chip">Impact <b>{c.impact}/5</b></span>
            <span class="chip">Effort <b>{c.effort}/5</b></span>
            <span class="chip">Priority <b>{c.priority}</b></span>
          </div>
          {snippet}
        </article>
        """

    def category_block(cat) -> str:
        shown = [c for c in cat.checks if c.status in ("fail", "warn")] + [c for c in cat.checks if c.status == "pass"]
        cards = "".join(check_card(c, i + 1) for i, c in enumerate(shown))
        delta = cat.score - cat.benchmark
        delta_txt = f"{delta:+.0f} vs benchmark"
        delta_cls = "up" if delta >= 0 else "down"
        return f"""
        <section class="category" id="cat-{cat.key}">
          <div class="cat-head">
            <div>
              <div class="eyebrow">{esc(cat.name)}</div>
              <h3>{_cat_title(cat.key)}</h3>
            </div>
            <div class="cat-score {_score_class(cat.score)}">
              <strong>{cat.score:.0f}</strong><span>/100</span>
              <em class="{delta_cls}">{delta_txt}</em>
            </div>
          </div>
          <p class="cat-intro">{_cat_intro(cat.key)}</p>
          <div class="checks">{cards}</div>
        </section>
        """

    cat_blocks = "".join(category_block(c) for c in result.categories)

    # ------------------------------------------------------------- priorities
    prio_cards = ""
    for i, c in enumerate(qw, 1):
        prio_cards += f"""
        <div class="prio">
          <div class="prio-rank">{i}</div>
          <div class="prio-body">
            <h4>{esc(c.title)}</h4>
            <p>{esc(c.evidence)}</p>
            <div class="chips">
              <span class="chip">Impact <b>{c.impact}/5</b></span>
              <span class="chip">Effort <b>{c.effort}/5</b></span>
              <span class="chip">{esc(_category_name(result, c.category))}</span>
            </div>
          </div>
        </div>"""

    # --------------------------------------------------------------- roadmap
    road = ""
    for col in roadmap_data:
        items = "".join(
            f"<li><span class='dot {c.status}'></span><div><b>{esc(c.title)}</b><br><small>{esc(c.evidence[:110])}</small></div></li>"
            for c in col["items"]
        ) or "<li class='muted'>No items in this bucket.</li>"
        road += f"""
        <div class="road-col">
          <div class="road-head"><b>{esc(col['label'])}</b><small>{esc(col['sub'])}</small></div>
          <ul>{items}</ul>
        </div>"""

    # -------------------------------------------------------------- scorecard
    cat_rows = ""
    for c in sorted(result.categories, key=lambda x: -x.weight):
        delta = c.score - c.benchmark
        cat_rows += f"""
        <tr>
          <td><b>{esc(c.name)}</b><div class="muted small">{_cat_short(c.key)}</div></td>
          <td class="num-cell">{c.score:.0f}</td>
          <td>
            <div class="bar"><span style="width:{c.score:.0f}%;background:{_bar_color(c.score)}"></span>
            <i style="left:{c.benchmark:.0f}%"></i></div>
          </td>
          <td class="{'good-text' if delta >= 0 else 'bad-text'}">{delta:+.0f}</td>
          <td><span class="grade-grade {_score_class(c.score)}">{c.grade}</span></td>
        </tr>"""

    # ------------------------------------------------------------ competitors
    comp_html = ""
    comps = (result.meta or {}).get("competitors") or []
    if comps:
        cat_keys = [(c.key, c.name) for c in result.categories]
        head = "".join(f"<th>{esc(n)}</th>" for _, n in cat_keys)
        rows = ""
        target_cats = {c.key: c.score for c in result.categories}
        all_rows = [{"url": result.final_url or result.target, "overall": result.overall,
                     "grade": result.grade, "cats": target_cats, "self": True}] + comps
        all_rows.sort(key=lambda r: -float(r.get("overall", 0)))
        for r in all_rows:
            name = re.sub(r"^https?://", "", r.get("url", "")).split("/")[0]
            cells = "".join(
                f"<td class='num-cell'>{float(r.get('cats', {}).get(k, 0)):.0f}</td>" for k, _ in cat_keys
            )
            cls = " style='background:#F2F6FF'" if r.get("self") else ""
            label = f"<b>{esc(name)}</b><div class='muted small'>your site</div>" if r.get("self") else esc(name)
            rows += (
                f"<tr{cls}><td>{label}</td><td class='num-cell'><b>{float(r.get('overall', 0)):.0f}</b></td>"
                f"<td><span class='grade-grade {_score_class(float(r.get('overall', 0)))}'>{esc(r.get('grade', ''))}</span></td>"
                f"{cells}</tr>"
            )
        comp_html = f"""
        <section class="section" id="competitors">
          <div class="section-head"><div class="eyebrow">Competitive context</div><h2>How the site compares</h2></div>
          <p class="muted">Same engine, same thresholds, up to three competitors and three pages each.</p>
          <div style="overflow-x:auto">
          <table>
            <thead><tr><th>Site</th><th>Overall</th><th>Grade</th>{head}</tr></thead>
            <tbody>{rows}</tbody>
          </table>
          </div>
        </section>"""

    # -------------------------------------------------------------- fix files
    fix_files = ""
    preferred = [
        ("robots.txt", "robots.txt", "Crawler and AI-agent permissions"),
        ("sitemap.xml", "sitemap.xml", "Starter sitemap from the crawled pages"),
        ("llms.txt", "llms.txt", "Curated context for AI assistants"),
        ("schema-organization.json", "Organization schema", "Business entity markup"),
        ("schema-faq.json", "FAQ schema", "Question/answer markup"),
        ("meta-tags.html", "Meta tags", "Titles, descriptions and social previews"),
        ("nginx-security.conf", "nginx headers", "HSTS, CSP and file-exposure protection"),
        ("htaccess-security.txt", "Apache headers", "Same protections for .htaccess"),
        ("netlify-_headers.txt", "Netlify headers", "Drop-in _headers file"),
        ("vercel.json", "Vercel config", "Header rules for Vercel"),
        ("answer-first-block.html", "Answer-first block", "Extractable summary for AI answers"),
    ]
    for key, label, desc in preferred:
        if key not in fixpack:
            continue
        lang = "json" if key.endswith(".json") else ("html" if key.endswith(".html") else "text")
        fix_files += f"""
        <details class="fixfile">
          <summary><span><b>{esc(label)}</b><small>{esc(desc)}</small></span><span class="file-name">{esc(key)}</span></summary>
          <div class="snippet"><div class="snippet-head"><span>{esc(key)}</span>
          <button class="copy" data-copy="{esc(fixpack[key])}">Copy</button></div>
          <pre><code class="lang-{lang}">{esc(fixpack[key])}</code></pre></div>
        </details>"""

    # ---------------------------------------------------------------- appendix
    appendix_rows = ""
    for c in sorted(result.checks, key=lambda x: (x.category, {"fail": 0, "warn": 1, "pass": 2, "info": 3}.get(x.status, 4))):
        appendix_rows += (
            f"<tr><td>{esc(c.id)}</td><td>{esc(c.title)}</td>"
            f"<td>{_badge(c.status)}</td><td class='num-cell'>{c.weight:g}</td></tr>"
        )

    robots_pre = esc(result.robots[:4000]) if result.robots else "No robots.txt returned."
    tech_list = ", ".join(result.tech[:14]) or "Not identified"
    ai_rows = ""
    for agent, state in sorted((result.robots_ai or {}).items()):
        cls = {"allowed": "good-text", "blocked": "bad-text", "unspecified": "muted"}.get(state, "muted")
        ai_rows += f"<tr><td>{esc(agent)}</td><td class='{cls}'>{esc(state)}</td></tr>"

    warnings_html = ""
    if result.warnings:
        warnings_html = (
            "<div class='notice'><b>Audit notes</b><ul>"
            + "".join(f"<li>{esc(w)}</li>" for w in result.warnings)
            + "</ul></div>"
        )

    diff_html = ""
    if previous:
        prev_checks = previous.get("checks") or {}
        cur = {c.id: c for c in result.checks}
        fixed, worsened, still = [], [], []
        for cid, c in cur.items():
            before = prev_checks.get(cid)
            if not before:
                continue
            if before in ("fail", "warn") and c.status == "pass":
                fixed.append(c)
            elif before == "pass" and c.status in ("fail", "warn"):
                worsened.append(c)
            elif before in ("fail", "warn") and c.status in ("fail", "warn"):
                still.append(c)

        def block(title, items, cls, empty):
            lis = "".join(f"<li><b>{esc(c.evidence[:130])}</b><br><small>{esc(c.title)}</small></li>" for c in items[:8])
            return f"""<div class="diff-col {cls}"><h4>{esc(title)} <span>{len(items)}</span></h4>
            <ul>{lis or f'<li class="muted">{esc(empty)}</li>'}</ul></div>"""

        delta = result.overall - float(previous.get("overall") or 0)
        try:
            prev_date = datetime.fromisoformat(str(previous.get("date"))).strftime("%d %b %Y")
        except Exception:
            prev_date = str(previous.get("date", ""))[:10]
        diff_html = f"""
        <section class="section" id="changes">
          <div class="section-head"><div class="eyebrow">Since the last audit · {esc(prev_date)}</div>
          <h2>What changed</h2></div>
          <p>Overall score is <b class="{'good-text' if delta >= 0 else 'bad-text'}">{delta:+.1f} points</b>
          versus {esc(prev_date)}. Check-level changes are below.</p>
          <div class="diff-grid">
            {block("Fixed", fixed, "fixed", "No checks moved to pass yet.")}
            {block("New issues", worsened, "new", "No regressions detected.")}
            {block("Still open", still, "open", "Nothing left open from the previous run.")}
          </div>
        </section>"""

    history_html = ""
    if history and len(history) >= 2:
        prev = history[-2][1]
        delta = result.overall - prev
        rows = "".join(
            f"<tr><td>{esc(d)}</td><td class='num-cell'>{v:.1f}</td>"
            f"<td class='{'good-text' if i == 0 or v >= history[i-1][1] else 'bad-text'}'>"
            f"{'' if i == 0 else f'{v - history[i-1][1]:+.1f}'}</td></tr>"
            for i, (d, v) in enumerate(history)
        )
        history_html = f"""
        <section class="section" id="history">
          <div class="section-head"><div class="eyebrow">Progress</div><h2>Score history</h2></div>
          <p>This audit is <b class="{'good-text' if delta >= 0 else 'bad-text'}">{delta:+.1f} points</b>
          versus the previous run.</p>
          {f'<img class="chart" src="{hist_chart}" alt="Score history">' if hist_chart else ''}
          <table style="margin-top:14px;max-width:520px">
            <thead><tr><th>Date</th><th>Score</th><th>Change</th></tr></thead>
            <tbody>{rows}</tbody>
          </table>
        </section>"""

    cta_url = brand.cta_url or brand.website
    comp_link = '<a href="#competitors">Competitors</a>' if (result.meta or {}).get("competitors") else ""
    diff_link = '<a href="#changes">Changes</a>' if previous else ""
    watermark_html = (
        '<div class="watermark">SAMPLE REPORT · FULL VERSION $99</div>'
        if getattr(opts, "watermark", False) else ""
    )
    badge_html = ""
    if (result.meta or {}).get("badge"):
        site_link = esc(result.final_url or result.target)
        badge_snippet = (f'<a href="{site_link}" target="_blank" rel="noopener">'
                         f'<img src="ai-readiness-badge.svg" alt="AI readiness score" width="300" height="110"></a>')
        badge_html = f"""
        <section class="section" id="badge">
          <div class="section-head"><div class="eyebrow">Share the result</div><h2>Embed your score</h2></div>
          <div class="badge-row">
            <img src="ai-readiness-badge.svg" alt="AI readiness score badge" width="300" height="110">
            <div>
              <p>Publish the badge on your site to show visitors (and AI assistants) that the business has been
              independently audited. It links back to this report when you host it.</p>
              <div class="snippet"><div class="snippet-head"><span>badge-embed.html</span>
              <button class="copy" data-copy="{esc(badge_snippet)}">Copy</button></div>
              <pre><code>{esc(badge_snippet)}</code></pre></div>
            </div>
          </div>
        </section>"""

    powered = (
        f"<a href='{esc(brand.website)}' target='_blank' rel='noopener'>Powered by {esc(brand.name)}</a>"
        if brand.show_powered_by
        else ""
    )

    # generate narrative "top 3 quick wins" for cover
    top3 = qw[:3]
    proj = projected(result, 5) if qw else {"score": result.overall, "delta": 0, "checks": []}
    proj_all = projected(result, 999) if qw else {"score": result.overall, "delta": 0, "checks": []}
    proj_cats = projected_categories(result, 5)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(result.final_url or result.target)} — Website Audit — {esc(brand.name)}</title>
<style>
:root{{
  --accent:{accent}; --ink:{ink}; --good:{good}; --bad:{bad}; --meh:{meh};
  --bg:#F6F8FC; --card:#FFFFFF; --line:#E4E9F1; --muted:#6B7A90; --soft:#EEF2F9;
}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);
 font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
 font-size:15px;line-height:1.6;-webkit-font-smoothing:antialiased}}
h1,h2,h3,h4{{margin:0;line-height:1.2;letter-spacing:-.02em}}
p{{margin:0 0 12px}}
a{{color:var(--accent);text-decoration:none}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 24px}}
.topbar{{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.9);backdrop-filter:blur(12px);
 border-bottom:1px solid var(--line);padding:10px 0}}
.topbar .wrap{{display:flex;align-items:center;justify-content:space-between;gap:16px}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:-.02em}}
.logomark{{width:28px;height:28px;border-radius:8px;background:var(--accent);display:grid;place-items:center;color:#fff;font-size:14px}}
.top-actions{{display:flex;gap:8px;align-items:center}}
.btn{{border:1px solid var(--line);background:#fff;color:var(--ink);padding:7px 12px;border-radius:8px;
 font-size:13px;font-weight:600;cursor:pointer}}
.btn.primary{{background:var(--accent);border-color:var(--accent);color:#fff}}
.cover{{background:
 radial-gradient(1000px 400px at 85% -10%, rgba(255,255,255,.16), transparent 60%),
 linear-gradient(135deg,{ink} 0%, #16325C 55%, {accent} 140%);
 color:#fff;border-radius:0 0 28px 28px;padding:56px 0 48px;margin-bottom:26px}}
.cover .wrap{{display:grid;grid-template-columns:1.35fr .65fr;gap:36px;align-items:center}}
.cover .eyebrow{{color:#9DB5E8}}
.cover h1{{font-size:44px;letter-spacing:-.03em;margin:8px 0 10px}}
.cover .domain{{font-size:17px;color:#C9D7F2;margin-bottom:22px}}
.cover .lede{{font-size:16px;color:#DCE6FA;max-width:560px}}
.cover-meta{{display:flex;gap:28px;margin-top:28px;flex-wrap:wrap}}
.cover-meta div{{font-size:12px;color:#9DB5E8;text-transform:uppercase;letter-spacing:.08em}}
.cover-meta b{{display:block;font-size:16px;color:#fff;letter-spacing:0;text-transform:none;margin-top:3px}}
.gauge-wrap{{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);border-radius:18px;padding:18px}}
.gauge-wrap img{{width:100%;display:block}}
.eyebrow{{font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}}
.watermark{{position:fixed;inset:0;z-index:999;pointer-events:none;display:grid;place-items:center;
 transform:rotate(-24deg);font-size:64px;font-weight:800;letter-spacing:.12em;color:rgba(31,94,255,.10);
 white-space:nowrap}}
.subnav{{border-bottom:1px solid var(--line);background:#fff;position:sticky;top:49px;z-index:19}}
.subnav .wrap{{display:flex;gap:18px;align-items:center;padding:9px 24px;font-size:12.5px;font-weight:600;color:#4A5D76;overflow-x:auto}}
.subnav a:hover{{color:var(--accent)}}
.subnav-spacer{{flex:1}}
.top-link{{color:var(--muted);font-weight:500}}
.category,.check,.section,.cover{{scroll-margin-top:92px}}
.section{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:34px;margin-bottom:22px}}
.section-head{{margin-bottom:18px}}
.section-head h2{{font-size:27px;margin-top:6px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:24px}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}}
.kpi .v{{font-size:30px;font-weight:800;letter-spacing:-.03em;line-height:1.1}}
.kpi .l{{font-size:12px;color:var(--muted);margin-top:4px;text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
.kpi.bad .v{{color:var(--bad)}} .kpi.good .v{{color:var(--good)}} .kpi.meh .v{{color:var(--meh)}}
.prose p{{font-size:15.5px;color:#2C3E57}}
.muted{{color:var(--muted)}} .small{{font-size:12.5px}}
.good-text{{color:var(--good);font-weight:700}} .bad-text{{color:var(--bad);font-weight:700}}
table{{width:100%;border-collapse:collapse}}
th{{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);text-align:left;
 border-bottom:1px solid var(--line);padding:10px 8px}}
td{{padding:12px 8px;border-bottom:1px solid var(--line);vertical-align:middle}}
tr:last-child td{{border-bottom:0}}
.num-cell{{font-variant-numeric:tabular-nums;font-weight:700}}
.bar{{position:relative;height:9px;background:var(--soft);border-radius:99px;min-width:140px}}
.bar span{{display:block;height:9px;border-radius:99px}}
.bar i{{position:absolute;top:-3px;width:2px;height:15px;background:var(--ink);opacity:.7}}
.grade-grade{{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:8px;font-weight:800;font-size:13px}}
.grade-grade.good{{background:#E5F7EF;color:var(--good)}} .grade-grade.ok{{background:#E8F0FE;color:#2F6FE0}}
.grade-grade.meh{{background:#FDF3E2;color:#B97A12}} .grade-grade.bad{{background:#FDECEC;color:var(--bad)}}
.projection{{display:flex;justify-content:space-between;align-items:center;gap:16px;background:#F2F6FF;
 border:1px solid #D6E2FF;border-radius:12px;padding:16px 18px;margin-bottom:16px}}
.projection span{{display:block;font-size:12px;color:#5A6B85;text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
.projection b{{font-size:30px;letter-spacing:-.03em;color:#1F5EFF}}
.projection b small{{font-size:13px;color:#5A6B85;font-weight:600}}
.proj-right{{text-align:right}}
.proj-delta{{display:inline-block;font-size:13px;font-weight:800;color:#0B7A50;background:#E5F7EF;border-radius:99px;padding:6px 12px;white-space:nowrap}}
.proj-all{{font-size:11.5px;color:#5A6B85;margin-top:6px}}
.proj-all b{{color:#0B1B33}}
.proj-cats{{font-size:12px;color:#5A6B85;margin:-6px 0 16px 2px}}
.projection b small{{margin-left:5px;vertical-align:3px}}
.prio{{display:flex;gap:16px;padding:16px 0;border-bottom:1px solid var(--line)}}
.prio:last-child{{border-bottom:0}}
.prio-rank{{width:34px;height:34px;border-radius:10px;background:var(--ink);color:#fff;display:grid;place-items:center;
 font-weight:800;flex:none}}
.prio-body h4{{font-size:16px;margin-bottom:4px}}
.prio-body p{{color:var(--muted);font-size:14px;margin-bottom:8px}}
.chips{{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}}
.chip{{font-size:11.5px;background:var(--soft);border-radius:99px;padding:4px 9px;color:#44566F}}
.chip b{{color:var(--ink)}}
.category{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:30px;margin-bottom:22px}}
.cat-head{{display:flex;justify-content:space-between;align-items:flex-start;gap:20px}}
.cat-head h3{{font-size:23px;margin-top:5px}}
.cat-score{{text-align:right;flex:none}}
.cat-score strong{{font-size:34px;letter-spacing:-.03em}}
.cat-score span{{color:var(--muted);font-size:13px}}
.cat-score em{{display:block;font-style:normal;font-size:11.5px;font-weight:700;margin-top:2px}}
.cat-score em.up{{color:var(--good)}} .cat-score em.down{{color:var(--bad)}}
.cat-score.good strong{{color:var(--good)}} .cat-score.ok strong{{color:#2F6FE0}}
.cat-score.meh strong{{color:var(--meh)}} .cat-score.bad strong{{color:var(--bad)}}
.cat-intro{{color:var(--muted);max-width:760px;margin:10px 0 18px}}
.check{{border:1px solid var(--line);border-left:4px solid var(--line);border-radius:12px;padding:18px 20px;margin-bottom:12px;background:#fff}}
.check.fail{{border-left-color:var(--bad)}} .check.warn{{border-left-color:var(--meh)}}
.check.pass{{border-left-color:var(--good)}} .check.info{{border-left-color:#9AA8BC}}
.check-top{{display:flex;justify-content:space-between;gap:14px;align-items:flex-start}}
.check-title{{display:flex;gap:10px;align-items:baseline}}
.check-title .num{{font-size:11px;color:var(--muted);font-weight:700;font-variant-numeric:tabular-nums}}
.check-title h4{{font-size:16px}}
.evidence{{color:#3C4F68;margin:10px 0 6px;font-size:14px}}
.badge{{font-size:10.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;border-radius:99px;padding:4px 9px;white-space:nowrap}}
.badge.pass{{background:#E5F7EF;color:#0B7A50}} .badge.warn{{background:#FDF3E2;color:#A56A0A}}
.badge.fail{{background:#FDECEC;color:#C0353A}} .badge.info{{background:#EEF2F9;color:#5A6B85}}
.check-grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:12px}}
.check-grid h5{{font-size:10.5px;text-transform:uppercase;letter-spacing:.09em;color:var(--muted);margin:0 0 4px}}
.check-grid p{{font-size:13.5px;color:#3C4F68;margin:0}}
.snippet{{margin-top:14px;border:1px solid #DDE3EC;border-radius:10px;overflow:hidden;background:#FBFCFE}}
.snippet-head{{display:flex;justify-content:space-between;align-items:center;padding:7px 12px;
 background:#F1F4F9;font-size:11px;color:var(--muted);font-weight:700;text-transform:uppercase;letter-spacing:.06em}}
.copy{{border:0;background:#fff;border:1px solid var(--line);border-radius:6px;font-size:11px;padding:3px 8px;cursor:pointer;color:#2C3E57}}
pre{{margin:0;padding:14px;overflow:auto;max-height:340px}}
code{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:12px;color:#213A57;white-space:pre-wrap;word-break:break-word}}
.road{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.road-col{{background:#FBFCFE;border:1px solid var(--line);border-radius:12px;padding:16px}}
.road-head{{display:flex;flex-direction:column;margin-bottom:10px}}
.road-head b{{font-size:14px}} .road-head small{{color:var(--muted);font-size:12px}}
.road ul{{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:10px}}
.road li{{display:flex;gap:9px;font-size:12.8px;color:#3C4F68}}
.dot{{width:8px;height:8px;border-radius:99px;background:var(--meh);margin-top:6px;flex:none}}
.dot.pass{{background:var(--good)}} .dot.fail{{background:var(--bad)}}
.fixfile{{border:1px solid var(--line);border-radius:12px;margin-bottom:10px;background:#fff;overflow:hidden}}
.fixfile summary{{display:flex;justify-content:space-between;align-items:center;padding:14px 16px;cursor:pointer;list-style:none}}
.fixfile summary::-webkit-details-marker{{display:none}}
.fixfile summary span:first-child{{display:flex;flex-direction:column}}
.fixfile summary small{{color:var(--muted);font-size:12px}}
.file-name{{font-family:ui-monospace,monospace;font-size:11px;background:var(--soft);padding:3px 7px;border-radius:6px;color:#4A5C75}}
.fixfile .snippet{{margin:0;border:0;border-top:1px solid var(--line);border-radius:0}}
.notice{{background:#FDF9EC;border:1px solid #F1DFAF;border-radius:12px;padding:16px;margin:16px 0}}
.notice ul{{margin:6px 0 0 18px;padding:0}}
.chart{{width:100%;display:block;margin-top:8px}}
.diff-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.diff-col{{border:1px solid var(--line);border-radius:12px;padding:16px;background:#FBFCFE}}
.diff-col h4{{font-size:13px;margin:0 0 10px;display:flex;justify-content:space-between}}
.diff-col h4 span{{font-weight:800;border-radius:99px;padding:1px 8px;font-size:11px;background:var(--soft);color:#44566F}}
.diff-col ul{{list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:9px}}
.diff-col li{{font-size:12.5px;color:#3C4F68;border-left:3px solid var(--line);padding-left:9px}}
.diff-col li small{{color:var(--muted);font-size:11px}}
.diff-col.fixed{{border-color:#BFE7D6}} .diff-col.fixed h4{{color:#0B7A50}} .diff-col.fixed li{{border-left-color:#0FA36B}}
.diff-col.new{{border-color:#F3C9CC}} .diff-col.new h4{{color:#C0353A}} .diff-col.new li{{border-left-color:#E5484D}}
.diff-col.open li{{border-left-color:#E9A23B}}
@media(max-width:900px){{.diff-grid{{grid-template-columns:1fr}}}}
.badge-row{{display:grid;grid-template-columns:320px 1fr;gap:24px;align-items:center}}
.badge-row img{{width:100%;max-width:320px;display:block}}
@media(max-width:700px){{.diff-grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.diff-col{{border:1px solid var(--line);border-radius:12px;padding:16px;background:#FBFCFE}}
.diff-col h4{{font-size:13px;margin:0 0 10px;display:flex;justify-content:space-between}}
.diff-col h4 span{{font-weight:800;border-radius:99px;padding:1px 8px;font-size:11px;background:var(--soft);color:#44566F}}
.diff-col ul{{list-style:none;padding:0;margin:0;display:flex;flex-direction:column;gap:9px}}
.diff-col li{{font-size:12.5px;color:#3C4F68;border-left:3px solid var(--line);padding-left:9px}}
.diff-col li small{{color:var(--muted);font-size:11px}}
.diff-col.fixed{{border-color:#BFE7D6}} .diff-col.fixed h4{{color:#0B7A50}} .diff-col.fixed li{{border-left-color:#0FA36B}}
.diff-col.new{{border-color:#F3C9CC}} .diff-col.new h4{{color:#C0353A}} .diff-col.new li{{border-left-color:#E5484D}}
.diff-col.open li{{border-left-color:#E9A23B}}
@media(max-width:900px){{.diff-grid{{grid-template-columns:1fr}}}}
.badge-row{{grid-template-columns:1fr}}}}
.cta{{background:linear-gradient(135deg,{ink},{accent});color:#fff;border-radius:18px;padding:38px;margin-bottom:22px}}
.cta h2{{font-size:26px;margin-bottom:8px}}
.cta p{{color:#DCE6FA;max-width:640px}}
.cta .btn{{margin-top:10px;background:#fff;color:{ink};border:0;padding:11px 18px;font-size:14px;display:inline-block}}
.footer{{text-align:center;color:var(--muted);font-size:12px;padding:24px 0 48px}}
.filters{{display:flex;gap:8px;margin:14px 0 4px;flex-wrap:wrap}}
.filters .btn.active{{background:var(--ink);color:#fff;border-color:var(--ink)}}
.two-col{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}
.mini-table td{{padding:8px 6px;font-size:13px}}
.mini-table th{{padding:8px 6px}}
.notice p{{margin:0}}
@media (max-width:900px){{
 .cover .wrap{{grid-template-columns:1fr}} .kpis{{grid-template-columns:repeat(2,1fr)}}
 .check-grid,.two-col,.road{{grid-template-columns:1fr}}
 .cover h1{{font-size:32px}}
}}
@media print{{
 body{{background:#fff;font-size:11pt}}
 .topbar,.subnav,.filters,.copy,.cta .btn,.badge-row .snippet{{display:none!important}}
 pre{{max-height:none!important;overflow:visible!important}}
 .check{{box-shadow:none!important}}
 .wrap{{max-width:none;padding:0}}
 .cover{{border-radius:0;margin:0 0 12px;padding:28px 0}}
 .section,.category,.cta{{border:1px solid #ddd;break-inside:auto;page-break-inside:auto;margin-bottom:12px}}
 .check{{break-inside:avoid;page-break-inside:avoid}}
 .section,.category{{page-break-before:always}}
 .category:first-of-type{{page-break-before:auto}}
 .cover{{page-break-after:always}}
 details{{display:block}}
 details>summary{{list-style:none}}
 .chart{{max-height:300px;object-fit:contain}}
 a{{color:inherit;text-decoration:none}}
}}
@page{{size:A4;margin:14mm}}
</style>
</head>
<body>
{watermark_html}
<header class="topbar">
  <div class="wrap">
    <div class="brand"><span class="logomark">A</span>{esc(brand.name)}<span class="muted small" style="font-weight:500">&nbsp;·&nbsp;{esc(brand.tagline)}</span></div>
    <div class="top-actions">
      {f'<a class="btn" href="report.pdf" download>Download PDF</a>' if opts.pdf else '<button class="btn" onclick="window.print()">Print / Save PDF</button>'}
      <a class="btn primary" href="{esc(cta_url)}" target="_blank" rel="noopener">Book a call</a>
    </div>
  </div>
</header>

<div class="subnav">
  <div class="wrap">
    <a href="#summary">Summary</a><a href="#scorecard">Scorecard</a><a href="#priorities">Priorities</a>
    {diff_link}{'' if getattr(opts, "watermark", False) else '<a href="#fixpack">Fix pack</a>'}<a href="#method">Method</a>
    <span class="subnav-spacer"></span>
    <a href="#top" class="top-link">Back to top ↑</a>
  </div>
</div>

<section class="cover" id="top">
  <div class="wrap">
    <div>
      <div class="eyebrow">Website audit · {date_str}</div>
      <h1>{esc(domain)}</h1>
      <div class="domain">{esc(headline(result))}</div>
      <p class="lede">{'The crawler could not read any page from this site. Check the URL, the server status, or bot protection, then re-run the audit. No score is reported because it would be misleading.' if (result.meta or {}).get('unreachable') else 'A prioritised, evidence-based review of search foundations, AI-search readiness, speed, security, accessibility, content and compliance — with copy-paste fixes for every issue found.'}</p>
      <div class="cover-meta">
        <div>Prepared for<b>{esc(prepared_for)}</b></div>
        <div>Pages audited<b>{result.page_count}</b></div>
        <div>Checks run<b>{len(result.checks)}</b></div>
        <div>Issues found<b>{counts['fail'] + counts['warn']}</b></div>
        <div>Audit time<b>{result.duration_s:.0f}s</b></div>
      </div>
    </div>
    <div class="gauge-wrap">
      {f'<img src="{cover_chart}" alt="Overall score gauge">' if cover_chart else ''}
    </div>
  </div>
</section>

<div class="wrap">

{warnings_html}

<div class="kpis">
  <div class="kpi {_score_class(result.overall)}"><div class="v">{result.overall:.0f}</div><div class="l">Overall score</div></div>
  <div class="kpi {_score_class(result.overall)}"><div class="v">{result.grade}</div><div class="l">Grade</div></div>
  <div class="kpi bad"><div class="v">{counts['fail']}</div><div class="l">Critical fixes</div></div>
  <div class="kpi meh"><div class="v">{counts['warn']}</div><div class="l">Warnings</div></div>
</div>

<section class="section" id="summary">
  <div class="section-head"><div class="eyebrow">Executive summary</div><h2>What the numbers mean</h2></div>
  <div class="prose">{''.join(f'<p>{esc(p)}</p>' for p in paras)}</div>
  <h3 style="font-size:17px;margin:22px 0 6px">Top three moves</h3>
  <div class="prio-wrap">
    {''.join(f'''<div class="prio"><div class="prio-rank">{i+1}</div><div class="prio-body">
      <h4>{esc(c.title)}</h4><p>{esc(c.fix)}</p>
      <div class="chips"><span class="chip">Impact <b>{c.impact}/5</b></span><span class="chip">Effort <b>{c.effort}/5</b></span></div>
    </div></div>''' for i, c in enumerate(top3))}
  </div>
</section>

<section class="section" id="scorecard">
  <div class="section-head"><div class="eyebrow">Scorecard</div><h2>Seven dimensions, one benchmark</h2></div>
  <table>
    <thead><tr><th>Category</th><th>Score</th><th>Against benchmark</th><th>Δ</th><th>Grade</th></tr></thead>
    <tbody>{cat_rows}</tbody>
  </table>
  {f'<img class="chart" src="{bars_chart}" alt="Category scores">' if bars_chart else ''}
</section>

{comp_html}

<section class="section" id="priorities">
  <div class="section-head"><div class="eyebrow">Priorities</div><h2>What to fix first</h2></div>
  <div class="projection">
    <div><span>Projected score after the top five fixes</span><b>{proj['score']:.0f}<small>/100</small></b></div>
    <div class="proj-right">
      <div class="proj-delta">{proj['delta']:+.1f} points</div>
      <div class="proj-all">All critical issues: <b>{proj_all['score']:.0f}/100</b> ({proj_all['delta']:+.0f})</div>
    </div>
  </div>
  <div class="proj-cats">{' · '.join(f"{c['name']} <b>{c['old']:.0f} → {c['new']:.0f}</b>" for c in proj_cats)}</div>
  <div class="prio-wrap">{prio_cards}</div>
  {f'<img class="chart" src="{matrix_chart}" alt="Impact versus effort matrix">' if matrix_chart else ''}
</section>

<section class="section">
  <div class="section-head"><div class="eyebrow">Roadmap</div><h2>The next 90 days</h2></div>
  <div class="road">{road}</div>
</section>

<div class="section-head" style="margin:34px 0 6px"><div class="eyebrow">Findings</div><h2 style="font-size:27px;margin-top:6px">Detailed checks</h2></div>
<div class="filters">
  <button class="btn active" data-filter="all">All ({len(result.checks)})</button>
  <button class="btn" data-filter="fail">Critical ({counts['fail']})</button>
  <button class="btn" data-filter="warn">Warnings ({counts['warn']})</button>
  <button class="btn" data-filter="pass">Passed ({counts['pass']})</button>
</div>
{cat_blocks}

{"" if getattr(opts, "watermark", False) else f'''<section class="section" id="fixpack">
  <div class="section-head"><div class="eyebrow">Implementation</div><h2>Copy-paste fix pack</h2></div>
  <p class="muted">These files are generated from the audit. Replace the TODOs with real business details before publishing.</p>
  {fix_files}
</section>'''}

{diff_html}

{history_html}

<section class="section" id="method">
  <div class="section-head"><div class="eyebrow">Method</div><h2>How this audit was produced</h2></div>
  <div class="two-col">
    <div>
      <p><b>Scope.</b> {result.page_count} page(s) crawled from {esc(result.final_url or result.target)} —
      {result.request_count} HTTP requests, completed in {result.duration_s:.0f}s on {date_str}.
      The crawler respects robots.txt, identifies itself and keeps a minimum delay between requests.</p>
      <p><b>What is measured.</b> Headers, raw HTML, TLS certificate, DNS and DMARC/SPF records are fetched directly.
      Speed figures are server responses and transfer sizes of the real assets, not synthetic lab scores.
      Security headers and exposed files are checked against the live host. Accessibility is assessed on the
      static DOM, which catches structural issues but not rendered contrast.</p>
      <p><b>Limitations.</b> No headless browser is used, so JavaScript-only content may be undercounted and
      Core Web Vitals are estimated from delivery metrics. Checks cover the crawled sample, not every URL.
      This report is a professional diagnostic, not a legal opinion.</p>
    </div>
    <div>
      <table class="mini-table">
        <tr><th>Technology detected</th><td>{esc(tech_list)}</td></tr>
        <tr><th>Server</th><td>{esc((result.pages[0].headers.get('server') if result.pages else '') or 'not disclosed')}</td></tr>
        <tr><th>TLS</th><td>{esc((result.tls or {}).get('protocol', 'n/a'))} · expires in {esc((result.tls or {}).get('days_left', 'n/a'))} days</td></tr>
        <tr><th>SPF</th><td>{'present' if (result.meta.get('email_auth') or {}).get('spf') else 'missing'}</td></tr>
        <tr><th>DMARC</th><td>{'present' if (result.meta.get('email_auth') or {}).get('dmarc') else 'missing'}</td></tr>
        <tr><th>Sitemap URLs</th><td>{len(result.sitemap_urls)}</td></tr>
        <tr><th>llms.txt</th><td>{'yes' if result.llms_txt else 'no'}</td></tr>
        <tr><th>Security contact</th><td>{'yes' if result.security_txt else 'no'}</td></tr>
      </table>
    </div>
  </div>

  <h3 style="font-size:17px;margin:24px 0 8px">AI crawler access</h3>
  <table class="mini-table" style="max-width:420px">
    <thead><tr><th>Agent</th><th>State</th></tr></thead>
    <tbody>{ai_rows or '<tr><td colspan="2" class="muted">robots.txt not available.</td></tr>'}</tbody>
  </table>

  <h3 style="font-size:17px;margin:24px 0 8px">robots.txt as served</h3>
  <div class="snippet"><div class="snippet-head"><span>live response</span></div><pre><code>{robots_pre}</code></pre></div>
</section>

<section class="section">
  <div class="section-head"><div class="eyebrow">Appendix</div><h2>Every check</h2></div>
  <table>
    <thead><tr><th>ID</th><th>Check</th><th>Status</th><th>Weight</th></tr></thead>
    <tbody>{appendix_rows}</tbody>
  </table>
</section>

<section class="cta">
  <h2>{esc(brand.cta_title)}</h2>
  <p>{esc(brand.cta_text)}</p>
  <a class="btn" href="{esc(cta_url)}" target="_blank" rel="noopener">Get the fixes done</a>
  <div style="margin-top:18px;font-size:13px;color:#C9D7F2">
    {esc(brand.email)} {('· ' + esc(brand.phone)) if brand.phone else ''} {('· ' + esc(brand.address)) if brand.address else ''}
  </div>
</section>

{badge_html}
<div class="footer">{esc(brand.footer_note)}<br>{powered}</div>
</div>

<script>
document.querySelectorAll('.copy').forEach(function(btn){{
  btn.addEventListener('click', function(){{
    var text = btn.getAttribute('data-copy') || '';
    navigator.clipboard.writeText(text).then(function(){{
      var old = btn.textContent; btn.textContent = 'Copied'; setTimeout(function(){{btn.textContent = old;}}, 1400);
    }});
  }});
}});
document.querySelectorAll('.filters .btn').forEach(function(btn){{
  btn.addEventListener('click', function(){{
    document.querySelectorAll('.filters .btn').forEach(function(b){{b.classList.remove('active');}});
    btn.classList.add('active');
    var f = btn.getAttribute('data-filter');
    document.querySelectorAll('.check').forEach(function(c){{
      if (f === 'all' || c.getAttribute('data-status') === f) {{ c.style.display = ''; }}
      else {{ c.style.display = 'none'; }}
    }});
  }});
}});
</script>
</body>
</html>"""


def _category_name(result: AuditResult, key: str) -> str:
    for c in result.categories:
        if c.key == key:
            return c.name
    return key


def _bar_color(score: float) -> str:
    if score >= 80:
        return "#0FA36B"
    if score >= 65:
        return "#2F6FE0"
    if score >= 50:
        return "#E9A23B"
    return "#E5484D"


def _cat_title(key: str) -> str:
    return {
        "seo": "Can search engines find and understand the site?",
        "ai": "Can AI assistants cite this business?",
        "perf": "Is the site fast enough to keep visitors?",
        "security": "Is the site safe for visitors and their data?",
        "a11y": "Can everyone use the site?",
        "content": "Does the content turn visitors into enquiries?",
        "compliance": "Are privacy and consent handled correctly?",
    }.get(key, key)


def _cat_intro(key: str) -> str:
    return {
        "seo": "Crawlability, metadata, structure and links — the plumbing every search engine depends on.",
        "ai": "Machine-readable facts, answer-first content and crawler permissions that determine whether ChatGPT, Claude, Perplexity and AI Overviews can cite the business.",
        "perf": "Measured server response, transfer weight and delivery headers — the numbers visitors feel on a phone.",
        "security": "Headers, TLS, email authentication and accidental exposure. One missing control can undo years of trust.",
        "a11y": "The WCAG issues detectable without rendering: labels, headings, focus, landmarks and zoom.",
        "content": "Clarity, proof and calls to action. This is where traffic becomes revenue.",
        "compliance": "Privacy, cookies and consent. Cheap to fix, expensive to ignore.",
    }.get(key, "")


def _cat_short(key: str) -> str:
    return {
        "seo": "titles, sitemaps, links, schema",
        "ai": "llms.txt, crawler access, entities, Q&A",
        "perf": "TTFB, payload, blocking, caching",
        "security": "headers, TLS, SPF/DMARC, leaks",
        "a11y": "labels, headings, focus, landmarks",
        "content": "offer, proof, CTA, readability",
        "compliance": "privacy, cookies, consent",
    }.get(key, "")
