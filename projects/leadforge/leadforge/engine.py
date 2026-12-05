"""LeadForge: find local businesses and score digital trust across three products."""
from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional
from urllib.parse import urlsplit

PROJECTS = Path(__file__).resolve().parents[2]
for _p in ("auditlift", "mailhealth", "accesscheck"):
    sys.path.insert(0, str(PROJECTS / _p))

from accesscheck.engine import run as access_run  # noqa: E402
from auditlift.config import AuditOptions, Brand  # noqa: E402
from auditlift.engine import audit as website_audit  # noqa: E402
from auditlift.leads import find as find_leads  # noqa: E402
from auditlift.models import AuditResult  # noqa: E402
from auditlift.net import registrable_domain  # noqa: E402
from mailhealth.checks import run as email_run  # noqa: E402
from mailhealth.dns import collect as email_collect  # noqa: E402

from .brand import BRAND  # noqa: E402


@dataclass
class Prospect:
    name: str
    website: str
    domain: str
    category: str
    city: str
    phone: str = ""
    email: str = ""
    address: str = ""
    website_score: Optional[float] = None
    ai_score: Optional[float] = None
    email_score: Optional[float] = None
    access_score: Optional[float] = None
    digital_score: Optional[float] = None
    grade: str = ""
    website_top: List[str] = field(default_factory=list)
    email_top: List[str] = field(default_factory=list)
    access_top: List[str] = field(default_factory=list)
    statement: str = ""
    error: str = ""
    snapshot: str = ""
    snapshot_pdf: str = ""
    draft: str = ""

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-z0-9.-]+", "-", self.domain.lower()).strip("-")


def grade_for(score: float) -> str:
    if score >= 90: return "A"
    if score >= 80: return "B"
    if score >= 70: return "C"
    if score >= 60: return "D"
    if score >= 45: return "E"
    return "F"


def digital_score(website: Optional[float], email: Optional[float], access: Optional[float]) -> float:
    parts = [(website, 0.40), (email, 0.30), (access, 0.30)]
    active = [(v, w) for v, w in parts if v is not None]
    if not active:
        return 0.0
    total_w = sum(w for _, w in active)
    return round(sum(v * w for v, w in active) / total_w, 1)


def _top(result, n: int = 2) -> List[str]:
    return [f.evidence for f in result.quick_wins[:n] if f.evidence]


_PRINT_LOCK = None


def _analyse_lead(i: int, lead, place: str, category: str, raw: str,
                  with_access: bool, with_blacklists: bool, note) -> Optional[Prospect]:
    if not lead.website:
        return None
    domain = registrable_domain(urlsplit(lead.website).netloc.lower())
    p = Prospect(name=lead.name, website=lead.website, domain=domain, category=category,
                 city=lead.city or place, phone=lead.phone, email=lead.email,
                 address=" ".join(x for x in (lead.street, lead.city) if x))
    note(f"[{i}] {p.name} — {domain}")
    try:
        opts = AuditOptions(max_pages=1, pdf=False, formats="json", charts=False,
                            fixpack=False, output_dir=os.path.join(raw, p.slug),
                            delay=0.1, timeout=10, connect_timeout=5,
                            max_links_to_check=0, max_resource_checks=3)
        w, _ = website_audit(lead.website, opts, Brand(), None)
        if not (w.meta or {}).get("unreachable"):
            p.website_score = round(w.overall, 1)
            ai = next((c.score for c in w.categories if c.key == "ai"), None)
            p.ai_score = round(ai, 1) if ai is not None else None
            p.website_top = _top(w)
    except Exception as exc:
        p.error = f"website: {exc}"[:120]
    try:
        data = email_collect(domain, check_blacklists=with_blacklists)
        m = email_run(domain, data)
        p.email_score = round(m.overall, 1)
        p.email_top = [f.evidence for f in m.quick_wins[:2]]
    except Exception as exc:
        p.error = (p.error + f" email: {exc}")[:200]
    if with_access:
        try:
            opts = AuditOptions(max_pages=3, pdf=False, formats="json", charts=False,
                                fixpack=False, delay=0.1, timeout=10, audit_security=False)
            a = access_run(lead.website, opts, None)
            if not (a.meta or {}).get("unreachable"):
                p.access_score = round(a.overall, 1)
                p.access_top = [f.evidence for f in a.quick_wins[:2]]
                p.statement = "found" if a.statement.found else "missing"
        except Exception as exc:
            p.error = (p.error + f" access: {exc}")[:240]
    p.digital_score = digital_score(p.website_score, p.email_score, p.access_score)
    p.grade = grade_for(p.digital_score)
    return p


def scan(
    place: str,
    category: str = "dentist",
    limit: int = 10,
    out: str = "leads",
    with_access: bool = True,
    with_blacklists: bool = False,
    workers: int = 2,
    pdf: bool = True,
    progress: Optional[Callable[[str], None]] = None,
) -> Dict[str, object]:
    def note(msg):
        if progress:
            try:
                progress(msg)
            except Exception:
                pass

    note(f"Finding {category} businesses in {place} …")
    leads = find_leads(place, category, limit=limit)
    note(f"{len(leads)} leads with websites; analysing with {max(1, workers)} worker(s) …")
    raw = os.path.join(out, "_raw")
    os.makedirs(raw, exist_ok=True)
    prospects: List[Prospect] = []
    from concurrent.futures import ThreadPoolExecutor, as_completed

    with ThreadPoolExecutor(max_workers=max(1, min(4, workers))) as pool:
        futures = {
            pool.submit(_analyse_lead, i, lead, place, category, raw,
                        with_access, with_blacklists, note): lead
            for i, lead in enumerate(leads, 1)
        }
        for fut in as_completed(futures):
            try:
                p = fut.result()
                if p:
                    prospects.append(p)
            except Exception as exc:
                lead = futures[fut]
                note(f"  failed: {getattr(lead, 'website', '')} — {exc}")
    prospects.sort(key=lambda x: (x.digital_score if x.digital_score is not None else 999))
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    base = os.path.join(out, f"prospects-{re.sub(r'[^a-z0-9]+','-',place.lower()).strip('-')}-{category}-{stamp}")
    os.makedirs(base, exist_ok=True)
    snapdir = os.path.join(base, "snapshots")
    draftdir = os.path.join(base, "drafts")
    os.makedirs(snapdir, exist_ok=True)
    os.makedirs(draftdir, exist_ok=True)
    for p in prospects:
        p.snapshot = os.path.join(snapdir, f"{p.slug}.html")
        p.draft = os.path.join(draftdir, f"{p.slug}.txt")
        with open(p.snapshot, "w", encoding="utf-8") as fh:
            fh.write(snapshot_html(p))
        with open(p.draft, "w", encoding="utf-8") as fh:
            fh.write(draft_text(p))
        if pdf:
            pdf_path = snapshot_pdf(p, os.path.join(snapdir, f"{p.slug}.pdf"))
            if pdf_path:
                p.snapshot_pdf = pdf_path
    _write_outputs(base, prospects)
    return {"prospects": prospects, "dir": base,
            "html": os.path.join(base, "prospects.html"),
            "csv": os.path.join(base, "prospects.csv")}


def draft_text(p: Prospect) -> str:
    lines = [
        f"To: {p.email}",
        f"Subject: {p.name} — three quick checks (website, email, accessibility)",
        "",
        "Hi,",
        "",
        f"I ran three checks on {p.domain} while researching {p.category} businesses in {p.city}.",
        f"The combined Digital Trust score is {p.digital_score:.0f}/100 ({p.grade}).",
        "",
    ]
    if p.website_score is not None:
        detail = p.website_top[0] if p.website_top else "the site has room to improve."
        lines.append(f"- Website / AI readiness: {p.website_score:.0f}/100 — {detail}")
    if p.email_score is not None:
        detail = p.email_top[0] if p.email_top else "the domain is missing some authentication records."
        lines.append(f"- Email trust: {p.email_score:.0f}/100 — {detail}")
    if p.access_score is not None:
        detail = p.access_top[0] if p.access_top else "there are accessibility gaps."
        lines.append(f"- Accessibility (EAA): {p.access_score:.0f}/100 — {detail}")
    lines += [
        "",
        "I put the three scores and the top fixes into a one-page snapshot. Happy to send it with",
        "no strings — and if useful, I can fix the priority items or send the full reports.",
        "",
        "Would that be useful?",
        "",
        "—",
        f"{BRAND.name} · {BRAND.email}",
        "If this isn't relevant, reply \"stop\" and I won't contact you again.",
    ]
    return "\n".join(lines)


def snapshot_html(p: Prospect) -> str:
    def card(label, score, color):
        return f"""<div class="card"><div class="l">{label}</div>
        <div class="s" style="color:{color}">{'' if score is None else f'{score:.0f}'}<small>{'' if score is None else '/100'}</small></div></div>"""

    def issues(items):
        return "".join(f"<li>{item}</li>" for item in items[:2]) or "<li>No data.</li>"

    color = "#0B7A50" if (p.digital_score or 0) >= 80 else "#2F6FE0" if (p.digital_score or 0) >= 65 else "#A56A0A" if (p.digital_score or 0) >= 50 else "#C0353A"
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{p.name} — Digital Trust snapshot</title>
<style>
body{{margin:0;background:#F4F6FB;color:#0B1B33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.55}}
.page{{max-width:820px;margin:24px auto;background:#fff;border:1px solid #DDE3EC;border-radius:16px;overflow:hidden}}
.hero{{background:linear-gradient(135deg,#0B1B33,#16325C 60%,{BRAND.color});color:#fff;padding:32px 40px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.hero h1{{margin:0;font-size:28px}} .hero .sub{{color:#C9D7F2;font-size:13.5px;margin-top:5px}}
.big{{font-size:56px;font-weight:800;letter-spacing:-.04em;line-height:1;color:{color}}}
.body{{padding:26px 40px}} .cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:18px}}
.card{{background:#F6F8FC;border:1px solid #DDE3EC;border-radius:10px;padding:14px}} .card .l{{font-size:10px;color:#5A6B85;text-transform:uppercase;letter-spacing:.06em;font-weight:700}}
.card .s{{font-size:30px;font-weight:800;letter-spacing:-.03em}} .card small{{font-size:12px;color:#5A6B85}}
h2{{font-size:16px;margin:16px 0 4px}} ul{{margin:0;padding-left:18px;font-size:13px;color:#3C4F68}} li{{margin-bottom:4px}}
.cta{{background:{BRAND.color};color:#fff;padding:18px 40px;display:flex;justify-content:space-between;align-items:center;gap:16px}}
.btn{{background:#fff;color:#0B1B33;border-radius:8px;padding:9px 14px;font-weight:700;font-size:12.5px;text-decoration:none}}
.foot{{padding:12px 40px 18px;color:#7A8AA0;font-size:11px}}
@media print{{body{{background:#fff}} .page{{margin:0;border:0;border-radius:0}}}}
</style></head><body><div class="page">
<div class="hero"><div><div style="font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:#9DB5E8;font-weight:800">Digital Trust snapshot · {p.city}</div>
<h1>{p.name}</h1><div class="sub">{p.website} · {p.category}</div></div><div style="text-align:right"><div class="big">{p.digital_score:.0f}</div><div style="font-size:11px;color:#C9D7F2">GRADE {p.grade}</div></div></div>
<div class="body"><div class="cards">
{card("Website / AI", p.website_score, BRAND.color)}
{card("Email trust", p.email_score, "#0F766E")}
{card("Accessibility", p.access_score, "#4338CA")}
</div>
<h2>Website / AI readiness</h2><ul>{issues(p.website_top)}</ul>
<h2>Email deliverability</h2><ul>{issues(p.email_top)}</ul>
<h2>Accessibility (EAA)</h2><ul>{issues(p.access_top)}{f'<li>Accessibility statement: {p.statement}.</li>' if p.statement else ''}</ul>
</div>
<div class="cta"><div><b>Want the detailed reports and fixes?</b><br><span style="font-size:12.5px;opacity:.9">{BRAND.email}</span></div><a class="btn" href="mailto:{BRAND.email}">Book a 15-min call</a></div>
<div class="foot">{BRAND.footer_note}</div>
</div></body></html>"""


def snapshot_pdf(p: Prospect, out_pdf: str) -> Optional[str]:
    try:
        from auditlift.report.fodt import Doc
        from auditlift.report.pdf import write_pdf
    except Exception:
        return None

    class B:
        name = BRAND.name
        color = BRAND.color
        ink = "#0B1B33"
        website = BRAND.website
        email = BRAND.email
        phone = BRAND.phone
        address = ""
        cta_title = "Want the detailed reports and fixes?"
        cta_text = "The full audits include evidence, prioritisation and a fix pack."
        cta_url = ""
        footer_note = BRAND.footer_note
        show_powered_by = True
        tagline = "Digital Trust snapshot"

    doc = Doc(B(), title="Digital Trust snapshot", header_footer=False)
    from datetime import datetime as _dt
    doc.cover_band([
        (BRAND.name.upper(), "CoverSub"),
        ("Digital Trust snapshot", "CoverTitle"),
        (p.name, "CoverSub"),
        (f"{p.domain} · {_dt.now().strftime('%d %B %Y')}", "CoverSmall"),
    ])
    doc.spacer(0.3)
    doc.kpi_row([
        (f"{p.digital_score:.0f}" if p.digital_score is not None else "—", "Digital Trust", "good" if (p.digital_score or 0) >= 75 else "bad"),
        (f"{p.website_score:.0f}" if p.website_score is not None else "—", "Website / AI", "good" if (p.website_score or 0) >= 75 else "warn"),
        (f"{p.email_score:.0f}" if p.email_score is not None else "—", "Email", "good" if (p.email_score or 0) >= 75 else "warn"),
        (f"{p.access_score:.0f}" if p.access_score is not None else "—", "Accessibility", "good" if (p.access_score or 0) >= 75 else "warn"),
    ])
    doc.spacer(0.15)
    doc.table([
        ["Area", "Score", "Top issue"],
        ["Website / AI", f"{p.website_score:.0f}" if p.website_score is not None else "—",
         p.website_top[0] if p.website_top else "No data"],
        ["Email trust", f"{p.email_score:.0f}" if p.email_score is not None else "—",
         p.email_top[0] if p.email_top else "No data"],
        ["Accessibility", f"{p.access_score:.0f}" if p.access_score is not None else "—",
         p.access_top[0] if p.access_top else "No data"],
    ], ["3.6cm", "1.8cm", "12.0cm"], cell_style="CellBody")
    doc.spacer(0.2)
    if p.statement:
        doc.p(f"Accessibility statement: {p.statement}.", "SmallText")
    doc.p(f"**Want the full reports and fixes?** {BRAND.email}", "LeadText")
    doc.p(BRAND.footer_note, "TinyText")
    return write_pdf(doc, out_pdf)


def _write_outputs(base: str, prospects: List[Prospect]) -> None:
    import csv
    fields = ["name", "website", "domain", "category", "city", "phone", "email", "address",
              "website_score", "ai_score", "email_score", "access_score", "digital_score",
              "grade", "statement", "snapshot", "snapshot_pdf", "draft", "error"]
    with open(os.path.join(base, "prospects.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for p in prospects:
            row = asdict(p)
            w.writerow({k: row.get(k, "") for k in fields})
    with open(os.path.join(base, "prospects.json"), "w", encoding="utf-8") as fh:
        json.dump([asdict(p) for p in prospects], fh, indent=2, ensure_ascii=False)
    with open(os.path.join(base, "prospects.html"), "w", encoding="utf-8") as fh:
        fh.write(leaderboard_html(prospects, base))


def leaderboard_html(prospects: List[Prospect], base: str) -> str:
    def avg(values):
        vals = [v for v in values if v is not None]
        return round(sum(vals) / len(vals), 1) if vals else None
    digital_avg = avg([p.digital_score for p in prospects])
    web_avg = avg([p.website_score for p in prospects])
    email_avg = avg([p.email_score for p in prospects])
    access_avg = avg([p.access_score for p in prospects])
    no_statement = sum(1 for p in prospects if p.statement == "missing")
    statement_share = round(100 * no_statement / len(prospects)) if prospects else 0
    kpis = f"""<div class="kpis">
      <div class="kpi"><b>{len(prospects)}</b><span>Prospects</span></div>
      <div class="kpi"><b>{digital_avg if digital_avg is not None else '—'}</b><span>Avg Digital Trust</span></div>
      <div class="kpi"><b>{web_avg if web_avg is not None else '—'}</b><span>Avg Website</span></div>
      <div class="kpi"><b>{email_avg if email_avg is not None else '—'}</b><span>Avg Email</span></div>
      <div class="kpi"><b>{access_avg if access_avg is not None else '—'}</b><span>Avg Access</span></div>
      <div class="kpi"><b>{statement_share}%</b><span>No statement</span></div>
    </div>"""
    rows = ""
    for i, p in enumerate(prospects, 1):
        color = "#0B7A50" if (p.digital_score or 0) >= 80 else "#2F6FE0" if (p.digital_score or 0) >= 65 else "#A56A0A" if (p.digital_score or 0) >= 50 else "#C0353A"
        snap = os.path.relpath(p.snapshot, base) if p.snapshot else ""
        rows += f"""<tr><td class="n">{i}</td><td><b>{p.name}</b><div class="m">{p.domain}</div></td>
        <td class="num" style="color:{color}">{'' if p.digital_score is None else f'{p.digital_score:.0f}'}</td>
        <td>{p.grade}</td><td class="num">{'' if p.website_score is None else f'{p.website_score:.0f}'}</td>
        <td class="num">{'' if p.email_score is None else f'{p.email_score:.0f}'}</td>
        <td class="num">{'' if p.access_score is None else f'{p.access_score:.0f}'}</td>
        <td>{'yes' if p.statement == 'found' else 'no' if p.statement else '—'}</td>
        <td>{f'<a href="{snap}">snapshot</a>' if snap else ''}</td></tr>"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{BRAND.name} — Digital Trust prospects</title>
<style>
body{{margin:0;background:#F5F7FB;color:#0B1B33;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.5}}
.wrap{{max-width:1100px;margin:0 auto;padding:34px 24px}}
.eyebrow{{font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:{BRAND.color}}}
h1{{font-size:30px;letter-spacing:-.03em;margin:6px 0}} .sub{{color:#5A6B85;margin-bottom:20px}}
table{{width:100%;border-collapse:collapse;background:#fff;border:1px solid #DDE3EC;border-radius:12px;overflow:hidden}}
th{{background:#0B1B33;color:#fff;font-size:10.5px;text-transform:uppercase;letter-spacing:.06em;text-align:left;padding:9px}}
td{{padding:9px;border-bottom:1px solid #DDE3EC;font-size:12.5px;vertical-align:top}} tr:last-child td{{border-bottom:0}}
.kpis{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:0 0 16px}}
.kpi{{background:#fff;border:1px solid #DDE3EC;border-radius:10px;padding:11px}}
.kpi b{{display:block;font-size:20px;letter-spacing:-.03em}} .kpi span{{font-size:9.5px;color:#5A6B85;text-transform:uppercase;letter-spacing:.05em;font-weight:700}}
.num{{font-variant-numeric:tabular-nums;font-weight:700;text-align:center}} .n{{color:#7A8AA0;font-weight:700}}
.m{{color:#7A8AA0;font-size:11px}} a{{color:{BRAND.color}}}
.note{{color:#7A8AA0;font-size:11.5px;margin-top:14px}}
@media(max-width:900px){{.kpis{{grid-template-columns:repeat(3,1fr)}}}}
</style></head><body><div class="wrap">
<div class="eyebrow">{BRAND.name} · local Digital Trust ranking</div><h1>Prospects, worst-first</h1>
<p class="sub">Combined score: website 40%, email 30%, accessibility 30%. Public data only.</p>
{kpis}
<table><thead><tr><th>#</th><th>Business</th><th>Digital</th><th>Grade</th><th>Web</th><th>Email</th><th>Access</th><th>Statement</th><th></th></tr></thead><tbody>{rows or '<tr><td colspan="9">No prospects.</td></tr>'}</tbody></table>
<p class="note">Generated by {BRAND.name}. Business data © OpenStreetMap contributors (ODbL). Scores are diagnostics; no guarantee of rankings, deliverability or legal compliance.</p>
</div></body></html>"""
