"""One-page quick audit for cold outreach."""
from __future__ import annotations

import base64
import html
import os
import re
from datetime import datetime

from .config import AuditOptions, Brand
from .models import AuditResult
from .report.fodt import Doc
from .score import projected
from .report.pdf import write_pdf


def _esc(v) -> str:
    return html.escape(str(v or ""), quote=True)


def _b64(path: str) -> str:
    if path and os.path.exists(path):
        with open(path, "rb") as fh:
            return "data:image/png;base64," + base64.b64encode(fh.read()).decode()
    return ""


def render_html(result: AuditResult, brand: Brand, gauge: str) -> str:
    domain = re.sub(r"^https?://", "", result.final_url or result.target).split("/")[0]
    date = datetime.now().astimezone().strftime("%d %B %Y")
    top = result.quick_wins[:5]
    proj = projected(result, 5) if top else {"score": result.overall, "delta": 0}
    rows = ""
    for i, c in enumerate(top, 1):
        rows += f"""
        <div class="finding">
          <div class="num">{i}</div>
          <div>
            <div class="ftitle">{_esc(c.title)}</div>
            <div class="fev">{_esc(c.evidence)}</div>
            <div class="ffix"><b>Fix:</b> {_esc(c.fix)}</div>
          </div>
          <span class="badge {c.status}">{'FIX' if c.status == 'fail' else 'WARN'}</span>
        </div>"""
    color = brand.color or "#1F5EFF"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(domain)} — quick website audit</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#F6F8FC;color:#0B1B33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}}
.page{{max-width:840px;margin:24px auto;background:#fff;border:1px solid #E4E9F1;border-radius:16px;overflow:hidden}}
.hero{{background:linear-gradient(135deg,#0B1B33,#16325C 60%,{color});color:#fff;padding:34px 40px;display:grid;grid-template-columns:1fr 220px;gap:20px;align-items:center}}
.hero h1{{margin:0;font-size:30px;letter-spacing:-.03em}}
.hero .sub{{color:#C9D7F2;font-size:14px;margin-top:6px}}
.hero img{{width:200px;display:block}}
.body{{padding:30px 40px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:22px}}
.kpi{{background:#F6F8FC;border:1px solid #E4E9F1;border-radius:10px;padding:12px}}
.kpi b{{display:block;font-size:24px;letter-spacing:-.03em}}
.kpi span{{font-size:11px;color:#63748C;text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
h2{{font-size:19px;margin:0 0 4px}}
.muted{{color:#63748C;font-size:13px;margin:0 0 14px}}
.finding{{display:grid;grid-template-columns:30px 1fr auto;gap:12px;padding:12px 0;border-top:1px solid #E4E9F1}}
.num{{width:26px;height:26px;border-radius:8px;background:#0B1B33;color:#fff;display:grid;place-items:center;font-size:12px;font-weight:700}}
.ftitle{{font-weight:700;font-size:14px}}
.fev{{font-size:13px;color:#3C4F68;margin:2px 0}}
.ffix{{font-size:12.5px;color:#63748C}}
.badge{{font-size:10px;font-weight:800;letter-spacing:.05em;border-radius:99px;padding:3px 8px;height:20px}}
.badge.fail{{background:#FDECEC;color:#C0353A}} .badge.warn{{background:#FDF3E2;color:#A56A0A}}
.cta{{background:{color};color:#fff;padding:22px 40px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.cta b{{font-size:16px}} .cta span{{font-size:13px;opacity:.9}}
.btn{{background:#fff;color:#0B1B33;border-radius:8px;padding:10px 16px;font-weight:700;font-size:13px;text-decoration:none;white-space:nowrap}}
.foot{{padding:14px 40px 22px;color:#7A8AA0;font-size:11px}}
@media print{{body{{background:#fff}} .page{{margin:0;border:0;border-radius:0}}}}
</style></head>
<body><div class="page">
  <div class="hero">
    <div>
      <div style="font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#9DB5E8;font-weight:800">Quick website audit · {_esc(date)}</div>
      <h1>{_esc(domain)}</h1>
      <div class="sub">{_esc(result.grade)} · {result.overall:.0f}/100 · {len(result.checks)} checks · {result.page_count} page(s)</div>
    </div>
    {f'<img src="{_b64(gauge)}" alt="Score gauge">' if gauge else ''}
  </div>
  <div class="body">
    <div class="kpis">
      <div class="kpi"><b>{result.overall:.0f}</b><span>Overall</span></div>
      <div class="kpi"><b>{_esc(result.grade)}</b><span>Grade</span></div>
      <div class="kpi"><b>{sum(1 for c in result.checks if c.status == 'fail')}</b><span>Critical</span></div>
      <div class="kpi"><b>{sum(1 for c in result.checks if c.status == 'warn')}</b><span>Warnings</span></div>
    </div>
    <h2>The five fixes that matter most</h2>
    <p class="muted">Measured from the live site. Fixing these five is projected to lift the score to
    <b>{proj['score']:.0f}/100 ({proj['delta']:+.1f})</b>. Full evidence, prioritisation and copy-paste
    files are in the complete report.</p>
    {rows}
  </div>
  <div class="cta">
    <div><b>{_esc(brand.cta_title)}</b><br><span>{_esc(brand.email)} {('· ' + _esc(brand.phone)) if brand.phone else ''}</span></div>
    <a class="btn" href="{_esc(brand.cta_url or brand.website)}">Book a 15-min call</a>
  </div>
  <div class="foot">{_esc(brand.footer_note)}</div>
</div></body></html>"""


def build_pdf(result: AuditResult, brand: Brand, gauge_path: str, out_pdf: str) -> str | None:
    domain = re.sub(r"^https?://", "", result.final_url or result.target).split("/")[0]
    date = datetime.now().astimezone().strftime("%d %B %Y")
    doc = Doc(brand, title="Quick website audit", header_footer=False)
    doc.cover_band(
        [
            (brand.name.upper(), "CoverSub"),
            ("Quick website audit", "CoverTitle"),
            (domain, "CoverSub"),
            (f"{result.grade} · {result.overall:.0f}/100 · {date}", "CoverSmall"),
        ],
        gauge_path=gauge_path,
    )
    doc.spacer(0.4)
    doc.kpi_row([
        (f"{result.overall:.0f}", "Overall", "good" if result.overall >= 70 else "bad"),
        (result.grade, "Grade", "good" if result.overall >= 70 else "bad"),
        (str(sum(1 for c in result.checks if c.status == "fail")), "Critical", "bad"),
        (str(sum(1 for c in result.checks if c.status == "warn")), "Warnings", "warn"),
    ])
    doc.spacer(0.2)
    proj = projected(result, 5)
    doc.p(f"Fixing these five is projected to lift the score to **{proj['score']:.0f}/100 "
          f"({proj['delta']:+.1f} points)**. This is a model estimate, not a guarantee.", "SmallText")
    doc.h2("The five fixes that matter most")
    rows = [["#", "Finding", "Evidence", "Fix"]]
    for i, c in enumerate(result.quick_wins[:5], 1):
        rows.append([str(i), c.title, c.evidence[:110], c.fix[:110]])
    doc.table(rows, ["0.6cm", "4.2cm", "6.2cm", "6.2cm"], cell_style="CellBody")
    doc.spacer(0.2)
    doc.p(
        f"**{brand.cta_title}** {brand.cta_text}",
        "LeadText",
    )
    doc.p(f"{brand.email} · {brand.phone} · {brand.website}", "SmallText")
    doc.p(brand.footer_note, "TinyText")
    return write_pdf(doc, out_pdf)
