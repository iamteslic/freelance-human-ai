"""HTML/PDF reports and DNS fix pack for MailHealth."""
from __future__ import annotations

import html
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from .brand import BRAND
from .checks import Report, _spf_suggestion, detect_provider, grade_for

BRAND_NAME = BRAND.name
BRAND_COLOR = BRAND.color
INK = "#0B1B33"
GOOD = "#0B7A50"
WARN = "#A56A0A"
BAD = "#C0353A"
MUTED = "#5A6B85"
LINE = "#DDE3EC"


def esc(v) -> str:
    return html.escape(str(v if v is not None else ""), quote=True)


def md_bold(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(text))


# ------------------------------------------------------------------ fix pack
def fixpack(report: Report) -> Dict[str, str]:
    d = report.domain
    mx = report.data.mx[0][1] if report.data.mx and report.data.mx[0][1] else "mail.provider.com"
    spf = _spf_suggestion(report.data)
    dmarc = f"v=DMARC1; p=none; rua=mailto:dmarc@{d}; fo=1"
    dmarc_enforced = f"v=DMARC1; p=quarantine; rua=mailto:dmarc@{d}; fo=1"
    dkim = (
        "selector._domainkey." + d + ' TXT "v=DKIM1; k=rsa; p=PUBLIC_KEY_FROM_PROVIDER"\n'
        "# Replace selector with the one your mail provider shows (often 'google', 'selector1' or 'default')."
    )
    mta = (
        f"_mta-sts.{d} TXT \"v=STSv1; id={datetime.now().strftime('%Y%m%d%H%M')}\"\n\n"
        f"# https://mta-sts.{d}/.well-known/mta-sts.txt\n"
        "version: STSv1\nmode: enforce\n"
        f"mx: {mx}\nmax_age: 86400\n"
    )
    tls = f'_smtp._tls.{d} TXT "v=TLSRPTv1; rua=mailto:tlsrpt@{d}"'
    bimi = (
        f"default._bimi.{d} TXT \"v=BIMI1; l=https://{d}/logo.svg; a=https://{d}/vmc.pem\"\n"
        "# BIMI requires DMARC p=quarantine/reject and a Verified Mark Certificate."
    )
    out = {
        "spf.txt": "# One TXT record at the domain root\n" + spf + "\n",
        "dmarc.txt": (
            "# Start in monitoring mode, then move to quarantine/reject.\n"
            + dmarc + "\n\n# After reviewing reports:\n" + dmarc_enforced + "\n"
        ),
        "dkim.txt": dkim + "\n",
        "mta-sts.txt": mta,
        "tls-rpt.txt": tls + "\n",
        "bimi.txt": bimi + "\n",
    }
    out["README-DNS.md"] = _fix_readme(report)
    return out


def _fix_readme(report: Report) -> str:
    d = report.domain
    lines = [
        f"# DNS fix pack — {d}",
        "",
        f"Current score: **{report.overall}/100 ({report.grade})**.",
        "",
        "## Deployment order",
        "",
        "1. **SPF** — merge into one TXT record at the root. Remove duplicates.",
        "2. **DKIM** — enable signing in the mail provider; publish the selector it gives you.",
        "3. **DMARC** — publish `p=none` with reporting first; move to quarantine/reject after 2–4 weeks.",
        "4. **MTA-STS / TLS-RPT** — add the TXT records and host the policy file over HTTPS.",
        "5. **DNSSEC** — enable at the registrar; publish the DS record.",
        "6. **BIMI** — optional, only after DMARC enforcement and a verified mark certificate.",
        "",
        "## Verify",
        "",
        "```bash",
        f"dig +short TXT {d}",
        f"dig +short TXT _dmarc.{d}",
        f"dig +short TXT selector._domainkey.{d}",
        "```",
        "",
        "Then re-run:",
        "",
        "```bash",
        f"python3 -m mailhealth check {d}",
        "```",
        "",
        "## Remaining issues",
        "",
    ]
    for c in report.quick_wins[:12]:
        lines.append(f"- **{c.title}** — {c.evidence}")
    lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------- summary
def summary(report: Report) -> List[str]:
    weak = sorted(report.categories, key=lambda c: c.score)[:2]
    fails = [c for c in report.checks if c.status == "fail"]
    warns = [c for c in report.checks if c.status == "warn"]
    provider = report.provider or "an unidentified mail provider"
    paras = [
        f"We checked the public DNS and mail configuration of **{report.domain}** across "
        f"authentication, policy enforcement, infrastructure and reputation. The domain scores "
        f"**{report.overall}/100 ({report.grade})**, with {len(fails)} critical issue(s) and "
        f"{len(warns)} warning(s). MX records point to {provider}."
    ]
    if all(c.score >= 80 for c in report.categories):
        warn_titles = ", ".join(c.title.lower() for c in warns[:3]) or "none"
        paras.append(
            "There is no weak category: authentication, enforcement, infrastructure and reputation "
            f"are all at 80 or above. The remaining warning(s): {warn_titles}. These are hardening "
            "and observability items, not delivery blockers."
        )
    elif weak:
        paras.append(
            "The weakest areas are "
            + " and ".join(f"{c.name.lower()} ({c.score:.0f}/100)" for c in weak)
            + ". These are the controls that decide whether Gmail, Outlook and corporate filters "
            "trust the domain or silently route its invoices and support email to spam."
        )
    if fails:
        ids = "; ".join(c.evidence[:110].rstrip(". ") for c in fails[:4])
        paras.append(
            "The critical findings are: " + ids + ". Each one has an exact DNS record in the fix pack. "
            "Most can be deployed in under an hour by whoever controls the domain."
        )
    else:
        paras.append(
            "There are no critical authentication failures. The remaining warnings are about "
            "hardening and observability: reporting, strict alignment, MTA-STS and DNSSEC."
        )
    paras.append(
        "This report reflects public DNS at the time of the audit. It does not test inbox placement, "
        "content, or sending reputation beyond public blacklists. Re-run after deployment to verify."
    )
    return paras


# ------------------------------------------------------------------------ html
def render_html(report: Report) -> str:
    now = datetime.now().astimezone()
    counts = {k: sum(1 for c in report.checks if c.status == k) for k in ("pass", "warn", "fail", "info")}
    score = report.overall
    color = GOOD if score >= 80 else "#2F6FE0" if score >= 65 else WARN if score >= 50 else BAD
    cat_rows = ""
    for c in sorted(report.categories, key=lambda x: -x.weight):
        delta = c.score - c.benchmark
        cat_rows += f"""
        <tr><td><b>{esc(c.name)}</b></td><td class="num">{c.score:.0f}</td>
        <td><div class="bar"><span style="width:{c.score:.0f}%;background:{color}"></span>
        <i style="left:{c.benchmark:.0f}%"></i></div></td>
        <td class="{'good' if delta >= 0 else 'bad'}">{delta:+.0f}</td>
        <td><span class="grade">{c.grade}</span></td></tr>"""

    def card(c) -> str:
        snip = ""
        if c.snippet:
            snip = f"""<div class="snip"><div class="snip-h"><span>DNS fix</span>
            <button class="copy" data-copy="{esc(c.snippet)}">Copy</button></div>
            <pre>{esc(c.snippet)}</pre></div>"""
        return f"""
        <article class="check {c.status}">
          <div class="check-h"><h4>{esc(c.title)}</h4><span class="badge {c.status}">{
            {'pass':'PASS','warn':'WARNING','fail':'FIX'}.get(c.status, 'INFO')}</span></div>
          <p class="ev">{esc(c.evidence)}</p>
          <div class="grid2"><div><h5>Why it matters</h5><p>{esc(c.why)}</p></div>
          <div><h5>What to do</h5><p>{esc(c.fix)}</p></div></div>
          <div class="chips"><span>Impact <b>{c.impact}/5</b></span><span>Effort <b>{c.effort}/5</b></span>
          <span>{esc(dict((k,n) for k,n,_,_ in __import__('mailhealth.checks', fromlist=['CATEGORY_DEFS']).CATEGORY_DEFS).get(c.category, c.category))}</span></div>
          {snip}
        </article>"""

    sections = ""
    for cat in sorted(report.categories, key=lambda x: -x.weight):
        cards = "".join(card(c) for c in sorted(cat.checks, key=lambda x: ({"fail":0,"warn":1,"pass":2,"info":3}[x.status], -x.impact)))
        sections += f"""
        <section class="section">
          <div class="section-head"><div class="eyebrow">{esc(cat.name)}</div>
          <h3>{cat.score:.0f}/100 · grade {cat.grade}</h3></div>
          {cards}
        </section>"""

    prio = "".join(
        f"""<div class="prio"><div class="n">{i}</div><div><h4>{esc(c.title)}</h4>
        <p>{esc(c.evidence)}</p><div class="chips"><span>Impact <b>{c.impact}/5</b></span>
        <span>Effort <b>{c.effort}/5</b></span></div></div></div>"""
        for i, c in enumerate(report.quick_wins[:6], 1)
    )

    pack = fixpack(report)
    pack_html = ""
    for name, content in pack.items():
        if name == "README-DNS.md":
            continue
        pack_html += f"""
        <details class="fix"><summary><b>{esc(name)}</b><span>{esc(name.split('.')[0].upper())}</span></summary>
        <div class="snip"><div class="snip-h"><span>{esc(name)}</span>
        <button class="copy" data-copy="{esc(content)}">Copy</button></div>
        <pre>{esc(content)}</pre></div></details>"""

    appendix = "".join(
        f"<tr><td>{esc(c.id)}</td><td>{esc(c.title)}</td><td>{esc(c.status)}</td><td class='num'>{c.weight:g}</td></tr>"
        for c in sorted(report.checks, key=lambda x: (x.category, x.id))
    )
    provider = report.provider or "not identified"
    dns_rows = "".join(
        f"<tr><td>{esc(k.replace('v=spf1','SPF').replace('v=DMARC1','DMARC'))[:100]}</td></tr>"
        for k in []
    )
    spf_rec = report.spf.records[0] if report.spf.records else "—"
    dmarc_rec = report.dmarc.records[0] if report.dmarc.records else "—"
    dkim_list = ", ".join(report.dkim.valid) if report.dkim.valid else "none found"

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(report.domain)} — Email deliverability audit</title>
<style>
:root{{--accent:{BRAND_COLOR};--ink:{INK};--good:{GOOD};--warn:{WARN};--bad:{BAD};--line:{LINE};--muted:{MUTED};--soft:#EEF6F5}}
*{{box-sizing:border-box}} body{{margin:0;background:#F5F8F8;color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-size:15px;line-height:1.6}}
h1,h2,h3,h4{{margin:0;line-height:1.2;letter-spacing:-.02em}} p{{margin:0 0 12px}} a{{color:var(--accent)}}
.wrap{{max-width:1060px;margin:0 auto;padding:0 24px}}
.top{{position:sticky;top:0;z-index:9;background:rgba(255,255,255,.92);backdrop-filter:blur(10px);border-bottom:1px solid var(--line);padding:10px 0}}
.top .wrap{{display:flex;justify-content:space-between;align-items:center}}
.brand{{display:flex;gap:9px;align-items:center;font-weight:800}} .mark{{width:28px;height:28px;border-radius:8px;background:var(--accent);color:#fff;display:grid;place-items:center;font-size:13px}}
.btn{{border:1px solid var(--line);background:#fff;border-radius:8px;padding:7px 12px;font-size:13px;font-weight:700;cursor:pointer;color:var(--ink);text-decoration:none}}
.btn.primary{{background:var(--accent);border-color:var(--accent);color:#fff}}
.cover{{background:radial-gradient(900px 380px at 88% -10%,rgba(255,255,255,.18),transparent 60%),linear-gradient(135deg,{INK},#123B4A 55%,{BRAND_COLOR} 145%);color:#fff;border-radius:0 0 26px 26px;padding:52px 0 44px;margin-bottom:24px}}
.cover .wrap{{display:grid;grid-template-columns:1.3fr .7fr;gap:32px;align-items:center}}
.eyebrow{{font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#8FD3CB}}
.cover h1{{font-size:44px;margin:8px 0 8px}} .cover .sub{{color:#C9E7E3;font-size:16px}}
.meta{{display:flex;gap:26px;margin-top:24px;flex-wrap:wrap;font-size:11px;color:#9FD8D2;text-transform:uppercase;letter-spacing:.08em}}
.meta b{{display:block;font-size:15px;color:#fff;text-transform:none;letter-spacing:0;margin-top:2px}}
.dial{{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.18);border-radius:18px;padding:22px;text-align:center}}
.dial .num{{font-size:72px;font-weight:800;letter-spacing:-.05em;line-height:1}} .dial .num small{{font-size:18px;color:#9FD8D2}}
.dial .g{{font-size:13px;font-weight:800;color:{color};margin-top:6px}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:0 0 22px}}
.kpi{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}}
.kpi b{{display:block;font-size:28px;letter-spacing:-.03em}} .kpi span{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
.section{{background:#fff;border:1px solid var(--line);border-radius:16px;padding:28px;margin-bottom:18px}}
.section-head{{margin-bottom:14px}} .section-head h2,.section-head h3{{font-size:22px;margin-top:4px}}
.prose p{{font-size:15px;color:#2C3E57}}
table{{width:100%;border-collapse:collapse}} th{{font-size:11px;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);text-align:left;border-bottom:1px solid var(--line);padding:9px 7px}} td{{padding:10px 7px;border-bottom:1px solid var(--line);font-size:13.5px;vertical-align:middle}} tr:last-child td{{border-bottom:0}}
.num{{font-variant-numeric:tabular-nums;font-weight:700}} .bar{{position:relative;height:8px;background:var(--soft);border-radius:99px;min-width:130px}} .bar span{{display:block;height:8px;border-radius:99px}} .bar i{{position:absolute;top:-3px;width:2px;height:14px;background:var(--ink);opacity:.7}}
.grade{{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:7px;background:var(--soft);font-weight:800;font-size:12px}}
.good{{color:var(--good);font-weight:700}} .bad{{color:var(--bad);font-weight:700}}
.prio{{display:flex;gap:14px;padding:14px 0;border-bottom:1px solid var(--line)}} .prio:last-child{{border-bottom:0}}
.prio .n{{width:32px;height:32px;border-radius:9px;background:var(--ink);color:#fff;display:grid;place-items:center;font-weight:800;flex:none}}
.prio h4{{font-size:15px}} .prio p{{color:var(--muted);font-size:13.5px;margin:3px 0 6px}}
.chips{{display:flex;gap:7px;flex-wrap:wrap;margin-top:6px}} .chips span{{font-size:11px;background:var(--soft);border-radius:99px;padding:3px 8px;color:#44566F}}
.check{{border:1px solid var(--line);border-left:4px solid var(--line);border-radius:10px;padding:14px 16px;margin-bottom:10px;background:#fff}}
.check.fail{{border-left-color:var(--bad)}} .check.warn{{border-left-color:var(--warn)}} .check.pass{{border-left-color:var(--good)}} .check.info{{border-left-color:#9AA8BC}}
.check-h{{display:flex;justify-content:space-between;gap:12px}} .check-h h4{{font-size:15px}}
.badge{{font-size:10px;font-weight:800;border-radius:99px;padding:3px 8px;height:18px;white-space:nowrap}}
.badge.pass{{background:#E5F7EF;color:#0B7A50}} .badge.warn{{background:#FDF3E2;color:#A56A0A}} .badge.fail{{background:#FDECEC;color:#C0353A}} .badge.info{{background:#EEF2F9;color:#5A6B85}}
.ev{{color:#3C4F68;font-size:13.5px;margin:8px 0}} .grid2{{display:grid;grid-template-columns:1fr 1fr;gap:16px}} .grid2 h5{{font-size:10px;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);margin:0 0 3px}} .grid2 p{{font-size:12.8px;color:#3C4F68;margin:0}}
.snip{{margin-top:10px;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#FBFCFE}}
.snip-h{{display:flex;justify-content:space-between;align-items:center;padding:6px 10px;background:#F1F4F9;font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}}
.copy{{border:1px solid var(--line);background:#fff;border-radius:5px;font-size:10px;padding:2px 7px;cursor:pointer}}
pre{{margin:0;padding:12px;overflow:auto;max-height:300px;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.5px;color:#213A57;white-space:pre-wrap}}
.fix{{border:1px solid var(--line);border-radius:10px;margin-bottom:8px}} .fix summary{{padding:12px 14px;cursor:pointer;display:flex;justify-content:space-between;list-style:none}} .fix summary span{{font-size:11px;color:var(--muted);font-family:monospace}}
.cta{{background:linear-gradient(135deg,{INK},{BRAND_COLOR});color:#fff;border-radius:16px;padding:32px;margin-bottom:18px}} .cta h2{{font-size:24px}} .cta p{{color:#D7F0ED;max-width:640px}}
.muted{{color:var(--muted)}}
.footer{{text-align:center;color:var(--muted);font-size:12px;padding:18px 0 40px}}
@media(max-width:850px){{.cover .wrap,.kpis,.grid2{{grid-template-columns:1fr}} .cover h1{{font-size:32px}}}}
@media print{{body{{background:#fff}} .top,.copy{{display:none!important}} .section,.cover,.cta{{break-inside:auto}} .check{{break-inside:avoid}} pre{{max-height:none;overflow:visible}} .cover{{page-break-after:always}} .section{{page-break-before:always}}}}
@page{{size:A4;margin:14mm}}
</style></head><body>
<div class="top"><div class="wrap"><div class="brand"><span class="mark">M</span>{BRAND_NAME} · Email deliverability</div>
<div><a class="btn" href="report.pdf" download>Download PDF</a> <a class="btn primary" href="mailto:{BRAND.email}">Book a call</a></div></div></div>

<header class="cover"><div class="wrap">
<div>
<div class="eyebrow">Email deliverability & domain trust · {now.strftime('%d %B %Y')}</div>
<h1>{esc(report.domain)}</h1>
<div class="sub">{esc(report.grade)} · {report.overall:.0f}/100 · {len(report.checks)} checks · {esc(provider)}</div>
<div class="meta"><div>Checks<b>{len(report.checks)}</b></div><div>Critical<b>{counts['fail']}</b></div>
<div>Warnings<b>{counts['warn']}</b></div><div>Audit time<b>{report.duration_s:.0f}s</b></div></div>
</div>
<div class="dial"><div class="num">{report.overall:.0f}<small>/100</small></div><div class="g">GRADE {esc(report.grade)}</div></div>
</div></header>

<div class="wrap">
<div class="kpis">
<div class="kpi"><b style="color:{color}">{report.overall:.0f}</b><span>Overall</span></div>
<div class="kpi"><b>{esc(report.grade)}</b><span>Grade</span></div>
<div class="kpi"><b style="color:var(--bad)">{counts['fail']}</b><span>Critical</span></div>
<div class="kpi"><b style="color:var(--warn)">{counts['warn']}</b><span>Warnings</span></div>
</div>

<section class="section"><div class="section-head"><div class="eyebrow">Executive summary</div><h2>Can this domain be trusted with business email?</h2></div>
<div class="prose">{''.join('<p>' + md_bold(p) + '</p>' for p in summary(report))}</div></section>

<section class="section"><div class="section-head"><div class="eyebrow">Scorecard</div><h2>Four layers of email trust</h2></div>
<table><thead><tr><th>Category</th><th>Score</th><th>Against benchmark</th><th>Δ</th><th>Grade</th></tr></thead><tbody>{cat_rows}</tbody></table>
</section>

<section class="section"><div class="section-head"><div class="eyebrow">Priorities</div><h2>What to fix first</h2></div>{prio}</section>

<div class="section-head" style="margin:26px 0 6px"><div class="eyebrow">Findings</div><h2 style="font-size:24px">Every check</h2></div>
{sections}

<section class="section"><div class="section-head"><div class="eyebrow">Implementation</div><h2>Copy-paste DNS fix pack</h2></div>
<p class="muted">Deploy in the order in <code>README-DNS.md</code>. Replace provider placeholders before publishing.</p>
{pack_html}</section>

<section class="section"><div class="section-head"><div class="eyebrow">Method</div><h2>How this was measured</h2></div>
<div class="grid2"><div>
<p>All data is public DNS: TXT, MX, A/AAAA, DS and CAA records, plus WHOIS and public blacklist zones. No mailbox, SMTP session or private data was accessed.</p>
<p>Limitations: blacklist queries can be rate-limited; DKIM selectors are discovered from common names, so a valid unpublished selector may not be listed; inbox placement and content filtering are not tested.</p>
</div><div>
<table><tr><th>SPF</th><td>{esc(spf_rec[:120])}</td></tr>
<tr><th>DMARC</th><td>{esc(dmarc_rec[:120])}</td></tr>
<tr><th>DKIM selectors</th><td>{esc(dkim_list)}</td></tr>
<tr><th>MX</th><td>{esc(', '.join(f'{p} {h}' for p,h in report.data.mx[:3]) or 'none')}</td></tr>
<tr><th>DNSSEC</th><td>{'yes' if report.data.ds else 'no'}</td></tr>
<tr><th>Provider</th><td>{esc(provider)}</td></tr></table>
</div></div></section>

<section class="section"><div class="section-head"><div class="eyebrow">Appendix</div><h2>Baseline data</h2></div>
<table><thead><tr><th>ID</th><th>Check</th><th>Status</th><th>Weight</th></tr></thead><tbody>{appendix}</tbody></table></section>

<section class="cta"><h2>Want these records deployed for you?</h2>
<p>We can publish the SPF, DKIM, DMARC, MTA-STS and TLS-RPT records, verify propagation, and re-run the audit to prove the result. Reply to this report to book a 15-minute call.</p>
<p style="margin-top:12px"><b>{BRAND.email}</b></p></section>

<div class="footer">Prepared by {BRAND_NAME}. Confidential — for the addressee only.<br>
Diagnostic opinion based on public DNS, not a guarantee of inbox placement.</div>
</div>
<script>
document.querySelectorAll('.copy').forEach(function(b){{b.addEventListener('click',function(){{
navigator.clipboard.writeText(b.getAttribute('data-copy')||'');var o=b.textContent;b.textContent='Copied';
setTimeout(function(){{b.textContent=o}},1200);}});}});
</script>
</body></html>"""


# ------------------------------------------------------------------------- pdf
def build_pdf(report: Report, out_pdf: str) -> Optional[str]:
    """Use AuditLift's flat-ODF builder when available; otherwise skip PDF."""
    projects = Path(__file__).resolve().parents[2]
    auditlift_dir = projects / "auditlift"
    if not auditlift_dir.exists():
        return None
    sys.path.insert(0, str(auditlift_dir))
    try:
        from auditlift.report.fodt import Doc  # type: ignore
        from auditlift.report.pdf import write_pdf  # type: ignore
    except Exception:
        return None

    class Brand:
        name = BRAND_NAME
        color = BRAND_COLOR
        ink = INK
        website = BRAND.website
        email = BRAND.email
        phone = ""
        address = ""
        cta_title = "Want these records deployed for you?"
        cta_text = ("We publish the SPF, DKIM, DMARC, MTA-STS and TLS-RPT records, verify propagation, "
                    "and re-run the audit to prove the result.")
        cta_url = ""
        footer_note = BRAND.footer_note
        show_powered_by = True
        tagline = "Email deliverability & domain trust"

    doc = Doc(Brand(), title="Email Deliverability & Domain Trust Audit", header_footer=True)
    now = datetime.now().astimezone()
    counts = {k: sum(1 for c in report.checks if c.status == k) for k in ("pass", "warn", "fail", "info")}
    doc.cover_band([
        (BRAND_NAME.upper(), "CoverSub"),
        ("Email Deliverability", "CoverTitle"),
        ("& Domain Trust Audit", "CoverTitle"),
        (report.domain, "CoverSub"),
        (now.strftime("%d %B %Y"), "CoverSmall"),
    ])
    doc.spacer(0.5)
    doc.p(f"Prepared for **{report.domain}**", "LeadText")
    doc.p(f"{report.grade} ({report.overall:.1f}/100): the domain is "
          + ("well configured." if report.overall >= 80 else "leaking trust at the authentication layer."),
          "BodyText")
    doc.kpi_row([
        (f"{report.overall:.0f}", "Overall", "good" if report.overall >= 75 else "bad"),
        (report.grade, "Grade", "good" if report.overall >= 75 else "bad"),
        (str(counts["fail"]), "Critical", "bad"),
        (str(counts["warn"]), "Warnings", "warn"),
    ])
    doc.spacer(0.2)
    doc.table([
        ["Scope", "Value"],
        ["Domain", report.domain],
        ["Mail provider", report.provider or "not identified"],
        ["Checks", str(len(report.checks))],
        ["Audit time", f"{report.duration_s:.0f} seconds"],
        ["Audit date", now.strftime("%d %B %Y, %H:%M")],
    ], ["4.4cm", "13cm"], cell_style="CellBody")
    doc.spacer(0.3)
    doc.p(f"**Contact:** {BRAND.email}" + (f" · {BRAND.phone}" if BRAND.phone else "")
          + (f" · {BRAND.website}" if BRAND.website else ""), "SmallText")
    doc.spacer(0.4)
    doc.divider()
    doc.eyebrow("In this report")
    doc.bullets([
        f"**{len(report.checks)} checks** across authentication, enforcement, infrastructure and reputation",
        "**Evidence and exact DNS records** for every failing control",
        "**A deployment order** for SPF, DKIM, DMARC, MTA-STS, TLS-RPT and DNSSEC",
        "**A re-check** to prove the domain is protected after the fixes",
    ], "BodyText")

    doc.page_break()
    doc.eyebrow("Executive summary")
    doc.h1("Can this domain be trusted with business email?")
    for para in summary(report):
        doc.p(para.replace("**", ""), "BodyText")
    doc.spacer(0.15)
    doc.h2("Scorecard")
    rows = [["Category", "Score", "Benchmark", "Delta", "Grade"]]
    for c in report.categories:
        rows.append([c.name, f"{c.score:.0f}", f"{c.benchmark:.0f}", f"{c.score - c.benchmark:+.0f}", c.grade])
    doc.table(rows, ["6.2cm", "2.4cm", "2.8cm", "3.0cm", "3.0cm"])

    doc.page_break()
    doc.eyebrow("Priorities")
    doc.h1("What to fix first")
    rows = [["#", "Fix", "Evidence"]]
    for i, c in enumerate(report.quick_wins[:8], 1):
        rows.append([str(i), c.title, c.evidence[:150]])
    doc.table(rows, ["0.8cm", "6.0cm", "10.6cm"])

    for cat in report.categories:
        relevant = [c for c in cat.checks if c.status in ("fail", "warn")]
        if not relevant:
            continue
        doc.page_break()
        doc.eyebrow(cat.name)
        doc.h1(f"{cat.name} — {cat.score:.0f}/100")
        for c in sorted(relevant, key=lambda x: ({"fail":0,"warn":1}[x.status], -x.impact)):
            doc.h2(c.title)
            doc.badge_line(c.status)
            doc.p(c.evidence, "BodyText")
            doc.p(f"**Why it matters:** {c.why}", "SmallText")
            doc.p(f"**What to do:** {c.fix}", "SmallText")
            if c.snippet:
                doc.code(c.snippet[:700])
            doc.spacer(0.1)

    doc.page_break()
    doc.eyebrow("Implementation")
    doc.h1("DNS fix pack")
    doc.p("Deploy in this order: SPF → DKIM → DMARC (monitor) → DMARC (enforce) → MTA-STS/TLS-RPT → DNSSEC.", "BodyText")
    for name, content in fixpack(report).items():
        if name == "README-DNS.md":
            continue
        doc.h2(name)
        doc.code(content[:1200])

    doc.page_break()
    doc.eyebrow("Method & appendix")
    doc.h1("How this was measured")
    doc.p("All data is public DNS: TXT, MX, A/AAAA, DS and CAA records, WHOIS and public blacklist zones. "
          "No mailbox or SMTP session was accessed. Blacklist queries can be rate-limited; DKIM selectors are "
          "discovered from common names. Inbox placement and content filtering are not tested.", "BodyText")
    rows = [["ID", "Check", "Status", "Weight"]]
    for c in sorted(report.checks, key=lambda x: (x.category, x.id)):
        rows.append([c.id, c.title, c.status.upper(), f"{c.weight:g}"])
    doc.table(rows, ["5.4cm", "8cm", "2.4cm", "1.6cm"], cell_style="CellBody")
    doc.spacer(0.2)
    doc.h2("Passed checks")
    rows = [["Check", "Evidence"]] + [[c.title, c.evidence[:140]] for c in report.checks if c.status == "pass"]
    doc.table(rows, ["6cm", "11cm"], cell_style="CellBody")

    doc.page_break()
    doc.spacer(2.5)
    doc.eyebrow("Next step")
    doc.h1("Want these records deployed for you?")
    doc.p("We can publish the records, verify propagation, and re-run the audit to prove the result.", "LeadText")
    doc.p(BRAND.email, "SmallText")
    doc.p("Prepared by MailHealth. Confidential — for the addressee only.", "TinyText")
    return write_pdf(doc, out_pdf)
