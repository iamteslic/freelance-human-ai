"""One-page MailHealth report for cold outreach."""
from __future__ import annotations

import html
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from .brand import BRAND as BRAND_CFG
from .checks import Report

BRAND = BRAND_CFG.name
COLOR = BRAND_CFG.color


def _esc(v) -> str:
    return html.escape(str(v or ""), quote=True)


def render_html(report: Report) -> str:
    color = "#0B7A50" if report.overall >= 80 else "#2F6FE0" if report.overall >= 65 else "#A56A0A" if report.overall >= 50 else "#C0353A"
    rows = ""
    for i, c in enumerate(report.quick_wins[:5], 1):
        rows += f"""
        <div class="finding"><div class="n">{i}</div><div>
          <div class="ev">{_esc(c.evidence)}</div>
          <div class="fx"><b>Fix:</b> {_esc(c.fix)}</div>
        </div><span class="badge {'f' if c.status=='fail' else 'w'}">{'FIX' if c.status=='fail' else 'WARN'}</span></div>"""
    fails = sum(1 for c in report.checks if c.status == "fail")
    warns = sum(1 for c in report.checks if c.status == "warn")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(report.domain)} — email deliverability check</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#F4F8F7;color:#0B1B33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}}
.page{{max-width:840px;margin:24px auto;background:#fff;border:1px solid #DDE3EC;border-radius:16px;overflow:hidden}}
.hero{{background:linear-gradient(135deg,#0B1B33,#123B4A 60%,{COLOR});color:#fff;padding:34px 40px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.hero h1{{margin:0;font-size:30px;letter-spacing:-.03em}} .hero .sub{{color:#C9E7E3;font-size:14px;margin-top:6px}}
.dial{{text-align:right}} .dial b{{font-size:54px;letter-spacing:-.04em;line-height:1}} .dial span{{display:block;font-size:11px;color:#9FD8D2;text-transform:uppercase;letter-spacing:.08em}}
.body{{padding:28px 40px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:20px}}
.kpi{{background:#F4F8F7;border:1px solid #DDE3EC;border-radius:10px;padding:11px}} .kpi b{{display:block;font-size:22px}} .kpi span{{font-size:10px;color:#5A6B85;text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
h2{{font-size:18px;margin:0 0 4px}} .muted{{color:#5A6B85;font-size:13px;margin:0 0 12px}}
.finding{{display:grid;grid-template-columns:28px 1fr auto;gap:12px;padding:11px 0;border-top:1px solid #DDE3EC}}
.n{{width:24px;height:24px;border-radius:7px;background:#0B1B33;color:#fff;display:grid;place-items:center;font-size:12px;font-weight:700}}
.ev{{font-size:13.5px;color:#2C3E57;font-weight:600}} .fx{{font-size:12.5px;color:#5A6B85;margin-top:2px}}
.badge{{font-size:10px;font-weight:800;border-radius:99px;padding:3px 8px;height:19px}} .badge.f{{background:#FDECEC;color:#C0353A}} .badge.w{{background:#FDF3E2;color:#A56A0A}}
.cta{{background:{COLOR};color:#fff;padding:20px 40px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.cta b{{font-size:15px}} .cta span{{font-size:12.5px;opacity:.9}} .btn{{background:#fff;color:#0B1B33;border-radius:8px;padding:9px 14px;font-weight:700;font-size:12.5px;text-decoration:none;white-space:nowrap}}
.foot{{padding:12px 40px 18px;color:#7A8AA0;font-size:11px}}
@media print{{body{{background:#fff}} .page{{margin:0;border:0;border-radius:0}}}}
</style></head><body><div class="page">
<div class="hero"><div><div style="font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#9FD8D2;font-weight:800">Email deliverability check · {datetime.now().strftime('%d %B %Y')}</div>
<h1>{_esc(report.domain)}</h1><div class="sub">{_esc(report.provider or 'Mail provider not identified')} · {len(report.checks)} checks</div></div>
<div class="dial"><b style="color:{color}">{report.overall:.0f}</b><span>out of 100 · {_esc(report.grade)}</span></div></div>
<div class="body">
<div class="kpis"><div class="kpi"><b>{report.overall:.0f}</b><span>Overall</span></div><div class="kpi"><b>{_esc(report.grade)}</b><span>Grade</span></div>
<div class="kpi"><b style="color:#C0353A">{fails}</b><span>Critical</span></div><div class="kpi"><b style="color:#A56A0A">{warns}</b><span>Warnings</span></div></div>
<h2>The five fixes that matter most</h2>
<p class="muted">Public DNS only. Full report includes the exact records for SPF, DKIM, DMARC, MTA-STS and TLS-RPT.</p>
{rows}
</div>
<div class="cta"><div><b>Can your domain be spoofed?</b><br><span>{BRAND_CFG.email}</span></div>
<a class="btn" href="mailto:{BRAND_CFG.email}">Book a 15-min call</a></div>
<div class="foot">Prepared by MailHealth. Diagnostic based on public DNS, not a guarantee of inbox placement.</div>
</div></body></html>"""


def build_pdf(report: Report, out_pdf: str) -> Optional[str]:
    projects = Path(__file__).resolve().parents[2]
    auditlift_dir = projects / "auditlift"
    if not auditlift_dir.exists():
        return None
    sys.path.insert(0, str(auditlift_dir))
    try:
        from auditlift.report.fodt import Doc
        from auditlift.report.pdf import write_pdf
    except Exception:
        return None

    class Brand:
        name = BRAND
        color = COLOR
        ink = "#0B1B33"
        website = BRAND_CFG.website
        email = BRAND_CFG.email
        phone = ""
        address = ""
        cta_title = "Can your domain be spoofed?"
        cta_text = "We publish the records and verify them."
        cta_url = ""
        footer_note = "Prepared by MailHealth."
        show_powered_by = True
        tagline = "Email deliverability & domain trust"

    doc = Doc(Brand(), title="Quick email deliverability check", header_footer=False)
    doc.cover_band([
        (BRAND.upper(), "CoverSub"),
        ("Quick email check", "CoverTitle"),
        (report.domain, "CoverSub"),
        (f"{report.grade} · {report.overall:.0f}/100 · {datetime.now().strftime('%d %B %Y')}", "CoverSmall"),
    ])
    doc.spacer(0.35)
    doc.kpi_row([
        (f"{report.overall:.0f}", "Overall", "good" if report.overall >= 75 else "bad"),
        (report.grade, "Grade", "good" if report.overall >= 75 else "bad"),
        (str(sum(1 for c in report.checks if c.status == "fail")), "Critical", "bad"),
        (str(sum(1 for c in report.checks if c.status == "warn")), "Warnings", "warn"),
    ])
    doc.spacer(0.15)
    doc.h2("The five fixes that matter most")
    rows = [["#", "Finding", "Fix"]]
    for i, c in enumerate(report.quick_wins[:5], 1):
        rows.append([str(i), c.evidence[:120], c.fix[:120]])
    doc.table(rows, ["0.6cm", "8cm", "8.4cm"], cell_style="CellBody")
    doc.spacer(0.2)
    doc.p("**Can your domain be spoofed?** We can publish SPF, DKIM, DMARC, MTA-STS and TLS-RPT, "
          "verify propagation, and re-run the audit to prove it.", "LeadText")
    doc.p(BRAND_CFG.email, "SmallText")
    return write_pdf(doc, out_pdf)
