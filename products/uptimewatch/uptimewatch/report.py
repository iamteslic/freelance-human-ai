"""HTML dashboard for UptimeWatch."""
from __future__ import annotations

import html
from datetime import datetime, timezone
from typing import Dict, List

from . import db

COLOR = "#0B5FFF"
INK = "#0B1B33"
GOOD = "#0B7A50"
WARN = "#A56A0A"
BAD = "#C0353A"


def esc(v) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def _ago(ts: str) -> str:
    try:
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        secs = (datetime.now(timezone.utc) - dt).total_seconds()
        if secs < 60:
            return "just now"
        if secs < 3600:
            return f"{int(secs//60)} min ago"
        if secs < 86400:
            return f"{int(secs//3600)} h ago"
        return f"{int(secs//86400)} d ago"
    except Exception:
        return ts[:16]


def render(db_path: str, days: int = 30) -> str:
    con = db.connect(db_path)
    monitors = db.list_monitors(con)
    total_checks = 0
    total_ok = 0
    all_ms = []
    expiring = 0
    cards = ""
    for m in monitors:
        hist = db.history(con, m["id"], days=days, limit=60)
        up = db.uptime(con, m["id"], days)
        last = db.latest(con, m["id"])
        fails = db.failures(con, m["id"], days, limit=5)
        changes = db.changes(con, m["id"], days, limit=3)
        total_checks += up["total"]
        total_ok += up["ok"]
        if up["avg_ms"]:
            all_ms.append(up["avg_ms"])
        ssl = last.get("ssl_days") if last else None
        if ssl is not None and ssl <= 30:
            expiring += 1
        if not last:
            state, state_color = "NO DATA", "#63748C"
        elif not last["ok"]:
            state, state_color = "DOWN", BAD
        elif ssl is not None and ssl <= 14:
            state, state_color = "SSL EXPIRING", BAD
        elif ssl is not None and ssl <= 30:
            state, state_color = "SSL SOON", WARN
        elif last.get("changed"):
            state, state_color = "CHANGED", WARN
        else:
            state, state_color = "UP", GOOD
        bars = "".join(
            f"<i class='{'ok' if h['ok'] else 'bad'}' title='{esc(h['ts'][:16])}'></i>" for h in hist[-40:]
        )
        incident_html = ""
        if fails:
            incident_html = "<div class='inc'><b>Recent failures</b><ul>" + "".join(
                f"<li><span>{esc(f['ts'][:16].replace('T',' '))}</span> {esc(f['error'] or f'HTTP {f['status']}')}</li>"
                for f in fails
            ) + "</ul></div>"
        change_html = ""
        if changes:
            change_html = f"<div class='chg'>{len(changes)} content change(s) detected</div>"
        cards += f"""
        <article class="card">
          <div class="card-h"><div><h3>{esc(m['name'] or m['url'])}</h3>
          <a href="{esc(m['url'])}" target="_blank" rel="noopener">{esc(m['url'])}</a></div>
          <span class="state" style="color:{state_color};border-color:{state_color}">{state}</span></div>
          <div class="stats">
            <div><b>{up['pct'] if up['pct'] is not None else '—'}%</b><span>uptime ({days}d)</span></div>
            <div><b>{up['avg_ms']} ms</b><span>avg response</span></div>
            <div><b>{ssl if ssl is not None else '—'}</b><span>SSL days left</span></div>
            <div><b>{up['total']}</b><span>checks</span></div>
          </div>
          <div class="bars">{bars or '<i class="none"></i>'}</div>
          <div class="meta">Last check: {_ago(last['ts']) if last else 'never'} · {esc((last['error'] if last else '') or '')[:90]}</div>
          {change_html}{incident_html}
        </article>"""

    overall = round(100.0 * total_ok / total_checks, 2) if total_checks else None
    avg_ms = round(sum(all_ms) / len(all_ms)) if all_ms else 0
    now = datetime.now().astimezone().strftime("%d %B %Y, %H:%M")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>UptimeWatch dashboard</title>
<style>
:root{{--accent:{COLOR};--ink:{INK};--good:{GOOD};--warn:{WARN};--bad:{BAD};--line:#DDE3EC;--muted:#63748C}}
*{{box-sizing:border-box}} body{{margin:0;background:#F5F7FB;color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 24px}}
header{{background:linear-gradient(135deg,{INK},#12325C 70%,{COLOR});color:#fff;padding:34px 0 30px}}
header .wrap{{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px}} .mark{{width:30px;height:30px;border-radius:9px;background:{COLOR};display:grid;place-items:center}}
h1{{font-size:30px;margin:14px 0 4px;letter-spacing:-.03em}} .sub{{color:#C9D7F2;font-size:13px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:-20px 0 22px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}}
.kpi b{{display:block;font-size:26px;letter-spacing:-.03em}} .kpi span{{font-size:10.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px}}
.card-h{{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}}
.card h3{{font-size:16px;margin:0 0 2px}} .card a{{font-size:11.5px;color:var(--muted);text-decoration:none}}
.hbtn{{background:#fff;color:{INK};border:0;border-radius:7px;padding:8px 12px;font-weight:700;font-size:12.5px;cursor:pointer}}
.state{{font-size:10px;font-weight:800;border:1px solid;border-radius:99px;padding:3px 8px;white-space:nowrap}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:14px 0}}
.stats b{{display:block;font-size:16px}} .stats span{{font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}}
.bars{{display:flex;gap:2px;height:22px;align-items:flex-end;margin:8px 0}}
.bars i{{flex:1;height:100%;border-radius:2px;background:#E8EDF5}} .bars i.ok{{background:#3DDC97}} .bars i.bad{{background:#FF6B6B}} .bars i.none{{background:#E8EDF5}}
.meta{{font-size:11.5px;color:var(--muted)}} .chg{{font-size:11.5px;color:var(--warn);margin-top:6px;font-weight:600}}
.inc{{margin-top:10px;border-top:1px solid var(--line);padding-top:8px}} .inc b{{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}}
.inc ul{{list-style:none;padding:0;margin:6px 0 0;font-size:11.5px;color:#3C4F68}} .inc li{{margin-bottom:3px}}
.inc span{{color:var(--muted);font-variant-numeric:tabular-nums;margin-right:6px}}
.empty{{background:#fff;border:1px dashed #C9D3E3;border-radius:14px;padding:30px;text-align:center;color:var(--muted)}}
footer{{color:var(--muted);font-size:11.5px;padding:26px 0 44px;text-align:center}}
@media(max-width:850px){{.grid,.kpis{{grid-template-columns:1fr 1fr}}}}
@media print{{header{{background:#fff;color:#111;border-bottom:2px solid #111}} .kpis{{margin-top:10px}} .card{{break-inside:avoid}}}}
</style></head><body>
<header><div class="wrap"><div><div class="brand"><span class="mark">U</span>UptimeWatch</div>
<h1>Website availability & SSL</h1><div class="sub">Last updated {now} · window {days} days</div></div>
<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
<form id="addform" style="display:flex;gap:6px"><input id="newurl" placeholder="https://example.com" aria-label="URL"
 style="padding:8px 10px;border-radius:7px;border:0;min-width:220px;font-size:12.5px">
<button class="hbtn" type="submit">Add</button></form>
<button class="hbtn" id="checknow">Check now</button></div></div></header>
<div class="wrap">
<div class="kpis">
<div class="kpi"><b>{len(monitors)}</b><span>Monitors</span></div>
<div class="kpi"><b style="color:{GOOD if (overall or 0)>=99 else WARN if (overall or 0)>=95 else BAD}">{overall if overall is not None else '—'}%</b><span>Overall uptime</span></div>
<div class="kpi"><b>{avg_ms} ms</b><span>Average response</span></div>
<div class="kpi"><b style="color:{BAD if expiring else INK}">{expiring}</b><span>SSL expiring ≤30d</span></div>
</div>
<div class="grid">{cards or '<div class="empty">No monitors yet. Add one with <code>python3 -m uptimewatch add https://example.com --name "Example"</code>.</div>'}</div>
<footer>Generated by UptimeWatch. Checks run from this machine; network location affects latency.<br>
A green dashboard is not a guarantee — monitor from more than one location for critical sites.</footer>
</div>
<script>
document.getElementById('checknow').addEventListener('click', async function(){{
  this.disabled=true; this.textContent='Checking…';
  await fetch('/api/check',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:'{{}}'}});
  location.reload();
}});
document.getElementById('addform').addEventListener('submit', async function(e){{
  e.preventDefault(); const url=document.getElementById('newurl').value.trim(); if(!url) return;
  const r=await fetch('/api/add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{url:url}})}});
  if(r.ok) location.reload(); else alert('Could not add that URL');
}});
</script>
</body></html>"""
