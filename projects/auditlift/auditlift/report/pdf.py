"""PDF report composition and LibreOffice conversion."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from datetime import datetime
from typing import Dict, List, Optional

from ..models import AuditResult
from ..score import exec_summary, headline, projected, projected_categories, roadmap
from .fodt import Doc, write_fodt

STATUS_LABEL = {"pass": "PASS", "warn": "WARNING", "fail": "FIX", "info": "INFO"}


def build(result: AuditResult, brand, opts, charts: Dict[str, str], fixpack: Dict[str, str]) -> Doc:
    """Full document (cover + body) used when a single PDF is required."""
    doc = Doc(brand, title="Website Health & AI-Readiness Audit")
    _cover(doc, result, brand, opts, charts)
    _body(doc, result, brand, opts, charts, fixpack, first=False)
    return doc


def build_cover(result: AuditResult, brand, opts, charts: Dict[str, str]) -> Doc:
    doc = Doc(brand, title="Website Health & AI-Readiness Audit", header_footer=False)
    _cover(doc, result, brand, opts, charts)
    return doc


def build_body(result: AuditResult, brand, opts, charts: Dict[str, str], fixpack: Dict[str, str],
               previous: Dict[str, object] | None = None) -> Doc:
    doc = Doc(brand, title="Website Health & AI-Readiness Audit")
    _body(doc, result, brand, opts, charts, fixpack, first=True, previous=previous)
    return doc


# ---------------------------------------------------------------------- cover
def _cover(doc: Doc, result: AuditResult, brand, opts, charts: Dict[str, str]) -> None:
    now = datetime.now().astimezone()
    domain = result.final_url.replace("https://", "").replace("http://", "").split("/")[0]
    counts = _counts(result)
    doc.cover_band(
        [
            (brand.name.upper(), "CoverSub"),
            ("Website Health &", "CoverTitle"),
            ("AI-Readiness Audit", "CoverTitle"),
            (domain, "CoverSub"),
            (now.strftime("%d %B %Y"), "CoverSmall"),
        ],
        gauge_path=charts.get("gauge_dark") or charts.get("gauge"),
    )
    doc.spacer(0.55)
    doc.p(prepared_for_line(opts), "LeadText")
    doc.p(headline(result), "BodyText")
    doc.spacer(0.15)
    doc.kpi_row(
        [
            (f"{result.overall:.0f}", "Overall score", _tone(result.overall)),
            (result.grade, "Grade", _tone(result.overall)),
            (str(counts["fail"]), "Critical fixes", "bad"),
            (str(counts["warn"]), "Warnings", "warn"),
        ]
    )
    doc.spacer(0.2)
    doc.table(
        [
            ["Scope", "Value"],
            ["Prepared for", opts.company or "Website owner"],
            ["Pages audited", str(result.page_count)],
            ["Checks run", str(len(result.checks))],
            ["HTTP requests", str(result.request_count)],
            ["Audit duration", f"{result.duration_s:.0f} seconds"],
            ["Audit date", now.strftime("%d %B %Y, %H:%M")],
            ["Prepared by", brand.name],
        ],
        ["4.4cm", "13cm"],
        cell_style="CellBody",
    )
    doc.spacer(0.3)
    doc.p(
        f"**Contact:** {brand.email}" + (f" · {brand.phone}" if brand.phone else "")
        + (f" · {brand.website}" if brand.website else ""),
        "SmallText",
    )
    doc.spacer(0.5)
    doc.divider()
    doc.eyebrow("In this report")
    doc.bullets(
        [
            f"**{len(result.checks)} checks** across search, AI readiness, speed, security, accessibility, content and privacy",
            "**Prioritised findings** with evidence, business impact and the exact change to make",
            "**A 30/60/90-day roadmap** that separates quick wins from strategic work",
            "**A copy-paste fix pack**: robots.txt, llms.txt, schema, meta tags and security headers",
        ],
        "BodyText",
    )


# ----------------------------------------------------------------------- body
def _body(doc: Doc, result: AuditResult, brand, opts, charts: Dict[str, str],
          fixpack: Dict[str, str], first: bool, previous: Dict[str, object] | None = None) -> None:
    counts = _counts(result)

    if not first:
        doc.page_break()
    doc.eyebrow("Executive summary")
    doc.h1("What the numbers mean")
    for para in exec_summary(result, brand):
        doc.p(para, "BodyText")
    doc.spacer(0.2)
    doc.h2("Top three moves")
    rows = [["#", "Action", "Why now", "Impact", "Effort"]]
    for i, c in enumerate(result.quick_wins[:3], 1):
        rows.append([str(i), c.title, c.evidence[:150], f"{c.impact}/5", f"{c.effort}/5"])
    doc.table(rows, ["0.8cm", "4.6cm", "8.6cm", "1.9cm", "1.5cm"])
    doc.spacer(0.2)
    if result.warnings:
        doc.h2("Audit notes")
        doc.bullets(result.warnings, "SmallText")

    # ---------------------------------------------------------------- scorecard
    doc.page_break()
    doc.eyebrow("Scorecard")
    doc.h1("Seven dimensions, one benchmark")
    doc.p(
        "Scores are weighted by the commercial impact of each category. The benchmark is the "
        "typical score we see for small and mid-sized business websites in this market.",
        "BodyText",
    )
    rows = [["Category", "Score", "Benchmark", "Delta", "Grade"]]
    for c in sorted(result.categories, key=lambda x: -x.weight):
        rows.append([c.name, f"{c.score:.0f}", f"{c.benchmark:.0f}", f"{c.score - c.benchmark:+.0f}", c.grade])
    doc.table(rows, ["6.2cm", "2.4cm", "2.8cm", "3.0cm", "3.0cm"])
    doc.spacer(0.15)
    if charts.get("bars"):
        doc.image(charts["bars"], width="16.6cm")
    comps = (result.meta or {}).get("competitors") or []
    if comps:
        doc.page_break()
        doc.h2("Competitive context")
        cat_keys = [c.key for c in result.categories]
        short_names = {"seo": "SEO", "ai": "AI", "perf": "Speed", "security": "Security",
                       "a11y": "A11y", "content": "Content", "compliance": "Privacy"}
        head = ["Site", "Score", "Grade"] + [short_names.get(k, k) for k in cat_keys]
        rows = [head]
        target = {"url": result.final_url or result.target, "overall": result.overall,
                  "grade": result.grade, "cats": {c.key: c.score for c in result.categories}}
        all_rows = [target] + comps
        all_rows.sort(key=lambda r: -float(r.get("overall", 0)))
        for r in all_rows:
            name = r.get("url", "").replace("https://", "").replace("http://", "").split("/")[0]
            rows.append([name + (" (you)" if r is target else ""), f"{float(r.get('overall', 0)):.0f}",
                         str(r.get("grade", ""))] + [f"{float(r.get('cats', {}).get(k, 0)):.0f}" for k in cat_keys])
        doc.table(rows, ["4.0cm", "1.5cm", "1.3cm"] + ["1.45cm"] * len(cat_keys), cell_style="CellBody")
    doc.spacer(0.15)
    if charts.get("matrix"):
        doc.h2("Impact versus effort")
        doc.p(
            "Items in the top-left quadrant deliver the most improvement for the least work. "
            "The detailed findings mark each item with an impact and effort score.",
            "BodyText",
        )
        doc.image(charts["matrix"], width="13.5cm")

    # --------------------------------------------------------------- priorities
    doc.page_break()
    doc.eyebrow("Priorities")
    doc.h1("What to fix first")
    proj = projected(result, 5)
    proj_all = projected(result, 999)
    doc.p(
        f"**Projected score after the top five fixes: {proj['score']:.0f}/100 "
        f"({proj['delta']:+.1f} points).** Fixing every critical and warning item is projected at "
        f"{proj_all['score']:.0f}/100 ({proj_all['delta']:+.0f}). The model is an estimate, not a promise.",
        "LeadText",
    )
    cat_deltas = projected_categories(result, 5)
    if cat_deltas:
        doc.p(" · ".join(f"{c['name']} {c['old']:.0f} → {c['new']:.0f}" for c in cat_deltas), "SmallText")
    rows = [["#", "Fix", "Evidence"]]
    for i, c in enumerate(result.quick_wins[:10], 1):
        rows.append([str(i), c.title, c.evidence[:170]])
    doc.table(rows, ["0.8cm", "6.0cm", "10.6cm"])
    doc.spacer(0.25)
    doc.h2("The next 90 days")
    for col in roadmap(result):
        doc.h2(col["label"] + " — " + col["sub"])
        doc.bullets(
            [f"{c.title} — {c.fix}" for c in col["items"]] or ["No items in this bucket."],
            "SmallText",
        )

    if previous:
        prev_checks = previous.get("checks") or {}
        cur = {c.id: c for c in result.checks}
        fixed = [c for cid, c in cur.items() if prev_checks.get(cid) in ("fail", "warn") and c.status == "pass"]
        worsened = [c for cid, c in cur.items() if prev_checks.get(cid) == "pass" and c.status in ("fail", "warn")]
        still = [c for cid, c in cur.items() if prev_checks.get(cid) in ("fail", "warn") and c.status in ("fail", "warn")]
        delta = result.overall - float(previous.get("overall") or 0)
        try:
            prev_date = datetime.fromisoformat(str(previous.get("date"))).strftime("%d %b %Y")
        except Exception:
            prev_date = str(previous.get("date", ""))[:10]
        doc.page_break()
        doc.eyebrow("Progress")
        doc.h1("What changed since the last audit")
        doc.p(
            f"Overall score: **{result.overall:.1f}** vs **{float(previous.get('overall') or 0):.1f}** "
            f"on {prev_date} (**{delta:+.1f} points**).", "LeadText"
        )
        doc.table(
            [["Status", "Checks"],
             ["Fixed (moved to pass)", str(len(fixed))],
             ["New issues (regressions)", str(len(worsened))],
             ["Still open", str(len(still))]],
            ["8cm", "4cm"], cell_style="CellBody",
        )
        doc.spacer(0.15)
        if fixed:
            doc.h2("Fixed")
            doc.bullets([f"{c.evidence[:140]} ({c.title})" for c in fixed[:6]], "SmallText")
        if worsened:
            doc.h2("New issues")
            doc.bullets([f"{c.evidence[:140]} ({c.title})" for c in worsened[:6]], "SmallText")
        if still:
            doc.h2("Still open")
            doc.bullets([f"{c.title}" for c in still[:8]], "SmallText")

    # ---------------------------------------------------------------- findings
    for cat in result.categories:
        doc.page_break()
        doc.eyebrow(cat.name)
        doc.h1(_cat_title(cat.key))
        doc.p(
            f"**Score: {cat.score:.0f}/100 ({cat.grade})** · benchmark {cat.benchmark:.0f} "
            f"({cat.score - cat.benchmark:+.0f}). {_cat_intro(cat.key)}",
            "LeadText",
        )
        failing = [c for c in cat.checks if c.status in ("fail", "warn")]
        passing = [c for c in cat.checks if c.status == "pass"]
        info = [c for c in cat.checks if c.status == "info"]

        if failing:
            for c in sorted(failing, key=lambda x: (-x.impact, x.effort)):
                doc.h2(c.title)
                doc.badge_line(c.status)
                doc.p(c.evidence, "BodyText")
                doc.p(f"**Why it matters:** {c.why}", "SmallText")
                doc.p(f"**What to do:** {c.fix}", "SmallText")
                if c.snippet:
                    doc.code(_clip(c.snippet, 900))
                doc.spacer(0.12)
        else:
            doc.p("No failures or warnings in this category.", "BodyText")

        if passing or info:
            rows = [["Check", "Status", "Evidence"]]
            for c in passing + info:
                rows.append([c.title, STATUS_LABEL.get(c.status, c.status), c.evidence[:150]])
            doc.h2("Passed checks")
            doc.table(rows, ["5.0cm", "2.0cm", "10.4cm"], cell_style="CellBody")

    # ------------------------------------------------------------------ fixpack
    doc.page_break()
    doc.eyebrow("Implementation")
    doc.h1("Copy-paste fix pack")
    doc.p(
        "These files are generated from the audit findings. Replace the TODO placeholders with real "
        "business details, deploy to staging first, and re-run the audit to verify the improvement.",
        "BodyText",
    )
    order = [
        ("robots.txt", "robots.txt — crawl and AI-agent permissions"),
        ("sitemap.xml", "sitemap.xml — starter sitemap"),
        ("llms.txt", "llms.txt — curated context for AI assistants"),
        ("schema-organization.json", "Organization schema"),
        ("meta-tags.html", "Meta tags and social previews"),
        ("nginx-security.conf", "Security headers (nginx)"),
        ("htaccess-security.txt", "Security headers (Apache)"),
        ("answer-first-block.html", "Answer-first summary block"),
    ]
    for key, label in order:
        if key in fixpack:
            doc.h2(label)
            doc.code(_clip(fixpack[key], 1400))

    # --------------------------------------------------------------- appendix
    doc.page_break()
    doc.eyebrow("Method & appendix")
    doc.h1("How this audit was produced")
    doc.p(
        f"The crawler fetched {result.page_count} page(s) and made {result.request_count} HTTP requests "
        f"against {result.final_url}. It respects robots.txt, identifies itself, and keeps a minimum delay "
        "between requests. Headers, raw HTML, TLS certificates, DNS records and security files were inspected "
        "directly. Speed figures are measured server responses and transfer sizes, not laboratory estimates. "
        "Accessibility is assessed on the static DOM: structural issues are detected, rendered contrast is not. "
        "No headless browser is used, so JavaScript-only content may be undercounted.",
        "BodyText",
    )
    doc.p(
        "This report is a professional diagnostic, not a legal opinion. Findings reflect the crawled sample at "
        "the time of the audit; sites change. Re-run the audit after deploying fixes.",
        "SmallText",
    )
    doc.h2("Technology detected")
    doc.p(", ".join(result.tech[:18]) or "Not identified", "SmallText")
    doc.h2("AI crawler access")
    ai_rows = [["Agent", "State"]]
    for agent, state in sorted((result.robots_ai or {}).items()):
        ai_rows.append([agent, state])
    doc.table(ai_rows, ["8cm", "5cm"], cell_style="CellBody")
    doc.spacer(0.2)
    doc.h2("Every check")
    rows = [["ID", "Check", "Status", "Weight"]]
    for c in sorted(result.checks, key=lambda x: (x.category, x.id)):
        rows.append([c.id, c.title, STATUS_LABEL.get(c.status, c.status), f"{c.weight:g}"])
    doc.table(rows, ["5.0cm", "8.2cm", "2.4cm", "1.8cm"], cell_style="CellBody")

    # -------------------------------------------------------------------- CTA
    doc.page_break()
    doc.spacer(2.4)
    doc.eyebrow("Next step")
    doc.h1(brand.cta_title)
    doc.p(brand.cta_text, "LeadText")
    doc.spacer(0.25)
    doc.h2("What happens next")
    doc.bullets(
        [
            "We walk through the findings and agree which fixes matter commercially.",
            "We implement the priority items, or hand the fix pack to your developer.",
            "We re-run the audit and show you the before/after score.",
        ],
        "BodyText",
    )
    doc.spacer(0.3)
    doc.table(
        [
            ["Contact", brand.email],
            ["Phone", brand.phone or "—"],
            ["Website", brand.website],
            ["Address", brand.address or "—"],
        ],
        ["4.0cm", "13.4cm"],
        header=False,
        cell_style="CellBody",
    )
    doc.spacer(0.3)
    doc.p(brand.footer_note, "TinyText")
    if brand.show_powered_by:
        doc.p(f"Prepared with {brand.name} — {brand.tagline}.", "TinyText")


# --------------------------------------------------------------------- helpers
def _counts(result: AuditResult) -> Dict[str, int]:
    out = {"pass": 0, "warn": 0, "fail": 0, "info": 0}
    for c in result.checks:
        out[c.status] = out.get(c.status, 0) + 1
    return out


def _tone(score: float) -> str:
    if score >= 75:
        return "good"
    if score >= 50:
        return "warn"
    return "bad"


def _clip(text: str, n: int) -> str:
    text = text or ""
    if len(text) <= n:
        return text
    return text[: n - 3] + "..."


def prepared_for_line(opts) -> str:
    if opts.company:
        return f"Prepared for **{opts.company}**"
    return "Prepared for the website owner"


def _cat_title(key: str) -> str:
    return {
        "seo": "Search foundations",
        "ai": "AI search readiness",
        "perf": "Speed & delivery",
        "security": "Security & trust",
        "a11y": "Accessibility",
        "content": "Content & conversion",
        "compliance": "Privacy & compliance",
    }.get(key, key.title())


def _cat_intro(key: str) -> str:
    return {
        "seo": "Crawlability, metadata, structure and links — the plumbing every search engine depends on.",
        "ai": "Machine-readable facts and crawler permissions that decide whether ChatGPT, Claude, Perplexity and AI Overviews can cite the business.",
        "perf": "Measured server response, transfer weight and delivery headers.",
        "security": "Headers, TLS, email authentication and accidental exposure.",
        "a11y": "WCAG issues detectable without rendering.",
        "content": "Clarity, proof and calls to action.",
        "compliance": "Privacy, cookies and consent.",
    }.get(key, "")


# ------------------------------------------------------------------ rendering
def _render_one(doc: Doc, out_pdf: str, timeout: int = 300) -> Optional[str]:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    out_pdf = os.path.abspath(out_pdf)
    work = os.path.join(tempfile.gettempdir(), "auditlift-build")
    os.makedirs(work, exist_ok=True)
    stamp = f"{os.getpid()}-{int(time.time()*1000)}-{id(doc) % 10000}"
    fodt = os.path.join(work, f"report-{stamp}.fodt")
    profile = os.path.join(work, f"profile-{stamp}")
    os.makedirs(profile, exist_ok=True)
    write_fodt(doc, fodt)
    cmd = [
        soffice,
        f"-env:UserInstallation=file://{profile}",
        "--headless",
        "--norestore",
        "--convert-to",
        "pdf:writer_pdf_Export",
        "--outdir",
        work,
        fodt,
    ]
    try:
        subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    produced = os.path.join(work, os.path.basename(fodt).rsplit(".", 1)[0] + ".pdf")
    if not os.path.exists(produced) or os.path.getsize(produced) < 5000:
        return None
    try:
        os.remove(fodt)
        shutil.rmtree(profile, ignore_errors=True)
    except Exception:
        pass
    return produced


def write_pdf(docs, out_pdf: str, timeout: int = 300) -> Optional[str]:
    """Render one or more Docs and merge them into a single PDF."""
    if isinstance(docs, Doc):
        docs = [docs]
    out_pdf = os.path.abspath(out_pdf)
    os.makedirs(os.path.dirname(out_pdf) or ".", exist_ok=True)
    parts: List[str] = []
    for i, doc in enumerate(docs):
        part = _render_one(doc, f"/tmp/auditlift-part-{i}.pdf", timeout=timeout)
        if not part:
            return None
        parts.append(part)
    if len(parts) == 1:
        shutil.move(parts[0], out_pdf)
        return out_pdf
    unite = shutil.which("pdfunite")
    if unite:
        r = subprocess.run([unite] + parts + [out_pdf], capture_output=True, text=True)
        for p in parts:
            try:
                os.remove(p)
            except Exception:
                pass
        if r.returncode == 0 and os.path.exists(out_pdf) and os.path.getsize(out_pdf) > 5000:
            return out_pdf
    # Fallback: concatenate with Ghostscript
    gs = shutil.which("gs")
    if gs:
        r = subprocess.run(
            [gs, "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", f"-sOutputFile={out_pdf}"] + parts,
            capture_output=True,
            text=True,
        )
        for p in parts:
            try:
                os.remove(p)
            except Exception:
                pass
        if r.returncode == 0 and os.path.exists(out_pdf):
            return out_pdf
    return None
