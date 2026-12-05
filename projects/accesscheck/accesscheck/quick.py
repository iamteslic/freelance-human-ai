"""One-page EAA readiness summary for outreach."""
from __future__ import annotations

import html
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

from .engine import Report

BRAND = "AccessCheck"
COLOR = "#4338CA"


def _e(v) -> str:
    return html.escape(str(v or ""), quote=True)


def render_html(report: Report) -> str:
    color = "#0B7A50" if report.overall >= 80 else "#2F6FE0" if report.overall >= 65 else "#A56A0A" if report.overall >= 50 else "#C0353A"
    rows = ""
    for i, f in enumerate(report.quick_wins[:5], 1):
        rows += f"""<div class="f"><div class="n">{i}</div><div><div class="ev">{_e(f.evidence)}</div>
        <div class="fx"><b>Fix:</b> {_e(f.fix)}</div></div>
        <span class="b {'x' if f.status=='fail' else 'w'}">{'FIX' if f.status=='fail' else 'WARN'}</span></div>"""
    st = "found" if report.statement.found else "not found"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{_e(report.domain)} — EAA readiness</title>
<style>
body{{margin:0;background:#F6F6FC;color:#0B1B33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}}
.page{{max-width:840px;margin:24px auto;background:#fff;border:1px solid #DDE3EC;border-radius:16px;overflow:hidden}}
.hero{{background:linear-gradient(135deg,#0B1B33,#26235C 60%,#4338CA);color:#fff;padding:32px 40px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.hero h1{{margin:0;font-size:30px;letter-spacing:-.03em}} .hero .s{{color:#D9D7FF;font-size:14px;margin-top:6px}}
.d{{text-align:right}} .d b{{font-size:54px;letter-spacing:-.04em;line-height:1}} .d span{{display:block;font-size:11px;color:#B9B7FF;text-transform:uppercase;letter-spacing:.08em}}
.body{{padding:26px 40px}} .k{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:18px}}
.k div{{background:#F6F6FC;border:1px solid #DDE3EC;border-radius:10px;padding:11px}} .k b{{display:block;font-size:22px}} .k span{{font-size:10px;color:#5A6B85;text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
h2{{font-size:18px;margin:0 0 4px}} .m{{color:#5A6B85;font-size:13px;margin:0 0 10px}}
.f{{display:grid;grid-template-columns:26px 1fr auto;gap:12px;padding:10px 0;border-top:1px solid #DDE3EC}}
.n{{width:24px;height:24px;border-radius:7px;background:#0B1B33;color:#fff;display:grid;place-items:center;font-size:12px;font-weight:700}}
.ev{{font-size:13.5px;font-weight:600}} .fx{{font-size:12.5px;color:#5A6B85;margin-top:2px}}
.b{{font-size:10px;font-weight:800;border-radius:99px;padding:3px 8px;height:19px}} .b.x{{background:#FDECEC;color:#C0353A}} .b.w{{background:#FDF3E2;color:#A56A0A}}
.cta{{background:#4338CA;color:#fff;padding:20px 40px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.btn{{background:#fff;color:#0B1B33;border-radius:8px;padding:9px 14px;font-weight:700;font-size:12.5px;text-decoration:none}}
.foot{{padding:12px 40px 18px;color:#7A8AA0;font-size:11px}}
@media print{{body{{background:#fff}} .page{{margin:0;border:0;border-radius:0}}}}
</style></head><body><div class="page">
<div class="hero"><div><div style="font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#B9B7FF;font-weight:800">EAA readiness check · {datetime.now().strftime('%d %B %Y')}</div>
<h1>{_e(report.domain)}</h1><div class="s">Statement: {st} · {len(report.pages)} pages reviewed</div></div>
<div class="d"><b style="color:{color}">{report.overall:.0f}</b><span>out of 100 · {_e(report.grade)}</span></div></div>
<div class="body"><div class="k"><div><b>{report.overall:.0f}</b><span>Overall</span></div><div><b>{_e(report.grade)}</b><span>Grade</span></div>
<div><b style="color:#C0353A">{sum(1 for f in report.findings if f.status=='fail')}</b><span>Critical</span></div>
<div><b style="color:#A56A0A">{sum(1 for f in report.findings if f.status=='warn')}</b><span>Warnings</span></div></div>
<h2>The five gaps that matter most</h2><p class="m">Static review of public HTML. Full report maps every finding to WCAG 2.2 and includes a statement template.</p>
{rows}</div>
<div class="cta"><div><b>Is your site ready for the EAA?</b><br><span>hello@accesscheck.example</span></div>
<a class="btn" href="mailto:hello@accesscheck.example">Book a 15-min call</a></div>
<div class="foot">Prepared by AccessCheck. Static readiness review — not a certification or legal advice.</div>
</div></body></html>"""


def build_pdf(report: Report, out_pdf: str) -> Optional[str]:
    projects = Path(__file__).resolve().parents[2]
    auditlift = projects / "auditlift"
    if not auditlift.exists():
        return None
    sys.path.insert(0, str(auditlift))
    try:
        from auditlift.report.fodt import Doc
        from auditlift.report.pdf import write_pdf
    except Exception:
        return None

    class B:
        name = BRAND
        color = COLOR
        ink = "#0B1B33"
        website = "https://accesscheck.example"
        email = "hello@accesscheck.example"
        phone = ""
        address = ""
        cta_title = "Is your site ready for the EAA?"
        cta_text = "We publish the statement and fix the priority WCAG issues."
        cta_url = ""
        footer_note = "Prepared by AccessCheck. Not a certification."
        show_powered_by = True
        tagline = "EAA accessibility readiness"

    doc = Doc(B(), title="Quick EAA readiness check", header_footer=False)
    doc.cover_band([(BRAND.upper(), "CoverSub"), ("EAA readiness", "CoverTitle"),
                    (report.domain, "CoverSub"),
                    (f"{report.grade} · {report.overall:.0f}/100 · {datetime.now().strftime('%d %B %Y')}", "CoverSmall")])
    doc.spacer(0.3)
    doc.kpi_row([(f"{report.overall:.0f}", "Overall", "good" if report.overall >= 75 else "bad"),
                 (report.grade, "Grade", "good" if report.overall >= 75 else "bad"),
                 (str(sum(1 for f in report.findings if f.status == "fail")), "Critical", "bad"),
                 (str(sum(1 for f in report.findings if f.status == "warn")), "Warnings", "warn")])
    doc.spacer(0.15)
    doc.h2("The five gaps that matter most")
    rows = [["#", "Evidence", "Fix"]]
    for i, f in enumerate(report.quick_wins[:5], 1):
        rows.append([str(i), f.evidence[:120], f.fix[:120]])
    doc.table(rows, ["0.6cm", "8cm", "8.4cm"], cell_style="CellBody")
    doc.spacer(0.2)
    doc.p("**Want the statement and fixes implemented?** We publish the statement, fix the priority "
          "WCAG issues and re-run the review.", "LeadText")
    doc.p("hello@accesscheck.example", "SmallText")
    return write_pdf(doc, out_pdf)
