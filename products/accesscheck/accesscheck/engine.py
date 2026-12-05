"""EAA / WCAG readiness engine built on AuditLift's crawler and a11y checks."""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlsplit

PROJECTS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECTS / "auditlift"))

from auditlift.analyze import a11y as a11y_mod  # noqa: E402
from auditlift.analyze import home as a11y_home  # noqa: E402
from auditlift.config import AuditOptions  # noqa: E402
from auditlift.crawl import Crawler, SiteData  # noqa: E402
from auditlift.extract import extract_page  # noqa: E402
from auditlift.net import Fetcher  # noqa: E402

CATEGORY_DEFS = [
    ("statement", "Accessibility statement", 0.30, 30.0),
    ("structure", "Structure & navigation", 0.35, 60.0),
    ("perceivable", "Perceivable content", 0.25, 55.0),
    ("contact", "Feedback & redress", 0.10, 50.0),
]

WCAG_MAP = {
    "seo.alt_text": "1.1.1 Non-text Content",
    "a11y.labels": "1.3.1 Info and Relationships / 3.3.2 Labels",
    "a11y.headings": "1.3.1 Info and Relationships / 2.4.6 Headings",
    "a11y.link_text": "2.4.4 Link Purpose",
    "a11y.iframes": "4.1.2 Name, Role, Value",
    "a11y.zoom": "1.4.4 Resize Text",
    "a11y.skip": "2.4.1 Bypass Blocks",
    "a11y.tables": "1.3.1 Info and Relationships",
    "a11y.aria_hidden": "4.1.2 Name, Role, Value",
    "a11y.tabindex": "2.4.3 Focus Order",
    "a11y.landmarks": "1.3.1 Info and Relationships",
    "a11y.autocomplete": "1.3.5 Identify Input Purpose",
    "a11y.lang": "3.1.1 Language of Page",
    "a11y.alt": "1.1.1 Non-text Content",
    "statement.found": "EAA Article 13 / accessibility statement",
    "statement.conformance": "EAA Article 13(2) / conformance level",
    "statement.date": "EAA Article 13(2) / review date",
    "statement.gaps": "EAA Article 13(2) / known limitations",
    "eaa.feedback": "EAA Article 13 / feedback mechanism",
}

STATEMENT_URL = re.compile(r"(accessib|statement|доступ|barrierefrei|accesibilidad|declaration|a11y)", re.I)
STATEMENT_LINK = re.compile(r"(accessibility|доступ|barrierefrei|accesibilidad|a11y)", re.I)


@dataclass
class Finding:
    id: str
    category: str
    title: str
    status: str
    weight: float = 1.0
    evidence: str = ""
    why: str = ""
    fix: str = ""
    impact: int = 3
    effort: int = 2
    snippet: str = ""
    wcag: str = ""

    @property
    def score(self) -> float:
        return {"pass": 100.0, "warn": 55.0, "fail": 0.0, "info": 100.0}.get(self.status, 100.0)

    @property
    def priority(self) -> int:
        return int(round(self.impact * 5 - self.effort * 2 + (5 if self.status == "fail" else 0)))


@dataclass
class Category:
    key: str
    name: str
    weight: float
    score: float
    benchmark: float
    findings: List[Finding]

    @property
    def grade(self) -> str:
        return grade_for(self.score)


@dataclass
class Statement:
    found: bool = False
    url: str = ""
    conformance: str = ""
    review_date: str = ""
    contact: str = ""
    gaps: bool = False
    enforcement: bool = False
    score: float = 0.0
    page_text: str = ""


@dataclass
class Report:
    domain: str
    final_url: str
    started_at: str
    duration_s: float
    pages: list
    findings: List[Finding]
    categories: List[Category]
    overall: float
    grade: str
    statement: Statement
    ecommerce: bool = False
    warnings: List[str] = field(default_factory=list)
    meta: Dict[str, object] = field(default_factory=dict)

    @property
    def quick_wins(self) -> List[Finding]:
        return sorted([f for f in self.findings if f.status in ("fail", "warn")],
                      key=lambda f: (-f.priority, f.effort))


def grade_for(score: float) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    if score >= 45:
        return "E"
    return "F"


def _finding(cid, cat, title, status, weight, evidence, why, fix, impact=3, effort=2, snippet="") -> Finding:
    return Finding(cid, cat, title, status, weight, evidence, why, fix, impact, effort, snippet,
                   WCAG_MAP.get(cid, ""))


def _fetch(site: SiteData, url: str, opts: AuditOptions):
    for p in site.pages:
        if p.ok and (p.final_url or p.url).rstrip("/") == (url or "").rstrip("/"):
            return p
    try:
        fetcher = Fetcher(opts.user_agent, timeout=opts.timeout, delay=0.2,
                          respect_robots=opts.respect_robots, deny_private=False)
        res = fetcher.get(url, max_bytes=1_200_000)
        if res.ok and "html" in res.content_type:
            return extract_page(res)
    except Exception:
        pass
    return None


def _find_statement(site: SiteData, opts: AuditOptions):
    for p in site.pages:
        if p.ok and STATEMENT_URL.search(p.url or "") and len(p.text or "") > 120:
            return p
    for p in site.pages:
        if not p.ok:
            continue
        for link in p.links:
            if link.internal and STATEMENT_LINK.search((link.text or "") + " " + (link.href or "")):
                page = _fetch(site, link.href, opts)
                if page and len(page.text or "") > 120:
                    return page
    base = site.final_url or site.target
    for path in ("/accessibility", "/accessibility-statement", "/en/accessibility",
                 "/declaration-accessibility", "/dostepnosc"):
        page = _fetch(site, urljoin(base, path), opts)
        if page and len(page.text or "") > 120:
            return page
    return None


def _analyse_statement(site: SiteData, opts: AuditOptions) -> Statement:
    page = _find_statement(site, opts)
    st = Statement()
    if page is None:
        return st
    text = page.text or ""
    low = text.lower()
    st.found = True
    st.url = page.final_url or page.url
    st.page_text = text[:20_000]
    m = re.search(r"WCAG\s*(2\.[12])\s*(?:level\s*)?(A{1,3})\b", text, re.I)
    if m:
        st.conformance = f"WCAG {m.group(1)} {m.group(2).upper()}"
    elif re.search(r"\bWCAG\b", text, re.I):
        st.conformance = "WCAG mentioned (no level)"
    date = ""
    m = re.search(
        r"(?i)(last (?:reviewed|updated|checked)|updated|обновлен|дата)[^0-9]{0,30}"
        r"([0-9]{1,2}[./-][0-9]{1,2}[./-][0-9]{2,4}|[0-9]{4}-[0-9]{2}-[0-9]{2}|[A-Za-z]+ [0-9]{4})",
        text,
    )
    if m:
        date = m.group(2)
    elif page.modified:
        date = page.modified[:10]
    st.review_date = date
    contacts = page.emails[:2] + page.phones[:2]
    if re.search(r"(?i)(contact|feedback|email|phone|form|связаться|контакт)", text):
        st.contact = ", ".join(contacts) if contacts else "contact section present"
    st.gaps = bool(re.search(r"(?i)(not accessible|known limitation|barrier|inaccessible|недоступ|ограничен)", text))
    st.enforcement = bool(re.search(r"(?i)(supervisory|authority|ombudsman|enforcement|complaint|жалоб|уполномочен|redress)", text))
    score = 40.0
    for ok in (st.conformance, date, st.contact, st.enforcement):
        if ok:
            score += 15
    st.score = min(100.0, score)
    return st


def run(target: str, opts: AuditOptions, progress=None) -> Report:
    def note(msg):
        if progress:
            try:
                progress(msg)
            except Exception:
                pass

    note(f"Crawling {target} …")
    site = Crawler(target, opts).run()
    started = datetime.now(timezone.utc).isoformat()
    pages = [p for p in site.pages if p.ok]
    final = site.final_url or site.target
    domain = urlsplit(final).netloc or final
    if not pages:
        f = _finding("eaa.reachable", "statement", "The site could be reached and reviewed", "fail", 5,
                     site.warnings[0] if site.warnings else "No HTML page could be fetched.",
                     "Every accessibility finding depends on reading the live pages.",
                     "Confirm the URL and that the site is online, then re-run.", 5, 1)
        return Report(domain, final, started, site.duration_s, site.pages, [f], [], 0.0, "F",
                      Statement(), False, site.warnings, {"unreachable": True})
    note("Running accessibility checks …")
    a11y_checks = a11y_mod.run(site, opts)
    findings: List[Finding] = []
    structure_ids = {"a11y.headings", "a11y.link_text", "a11y.skip", "a11y.tables",
                     "a11y.aria_hidden", "a11y.tabindex", "a11y.landmarks"}
    perceivable_ids = {"a11y.labels", "a11y.iframes", "a11y.zoom", "a11y.autocomplete"}
    for c in a11y_checks:
        cat = "structure" if c.id in structure_ids else "perceivable" if c.id in perceivable_ids else "structure"
        findings.append(Finding(c.id, cat, c.title, c.status, c.weight, c.evidence, c.why, c.fix,
                                c.impact, c.effort, c.snippet, WCAG_MAP.get(c.id, "")))
    home = a11y_home(site)
    if home and home.lang:
        findings.append(_finding("a11y.lang", "structure", "Page language is declared", "pass", 1,
                                 f"lang={home.lang}", "Screen readers need the page language.", "—", 2, 1))
    else:
        findings.append(_finding("a11y.lang", "structure", "Page language is declared", "fail", 1,
                                 "No <html lang> attribute.", "Screen readers may read the page in the wrong language.",
                                 'Set <html lang="en"> (or the correct locale).', 3, 1, '<html lang="en">'))
    imgs = home.images if home else []
    if imgs:
        coverage = round(100.0 * sum(1 for i in imgs if i.alt is not None) / len(imgs), 1)
        status = "pass" if coverage >= 90 else "warn" if coverage >= 60 else "fail"
        findings.append(_finding("a11y.alt", "perceivable", "Images have alternative text", status, 2.4,
                                 f"{coverage}% of {len(imgs)} images have an alt attribute.",
                                 "Alt text is how non-visual users (and search engines) understand images.",
                                 "Describe meaningful images; use alt=\"\" for decorative ones.", 4, 2,
                                 '<img src="team.jpg" alt="Dr Jane Smith, clinical lead">'))
    else:
        findings.append(_finding("a11y.alt", "perceivable", "Images have alternative text", "info", 2.4,
                                 "No images in the initial HTML.", "Alt text may still be needed for CSS/lazy images.", "—"))
    st = _analyse_statement(site, opts)
    if st.found:
        status = "pass" if st.score >= 80 else "warn" if st.score >= 50 else "fail"
        findings.append(_finding("statement.found", "statement", "An accessibility statement is published", status, 4,
                                 f"Statement at {st.url} · quality {st.score:.0f}/100"
                                 + (f" · {st.conformance}" if st.conformance else " · no conformance level")
                                 + (f" · reviewed {st.review_date}" if st.review_date else " · no review date"),
                                 "The EAA expects a public statement describing conformance, gaps and how to complain.",
                                 "Publish a complete statement with conformance level, date, known gaps, contact and redress.",
                                 5, 2))
        findings.append(_finding("statement.conformance", "statement", "The statement declares a conformance level",
                                 "pass" if st.conformance else "warn", 2,
                                 f"Conformance: {st.conformance or 'not found'}",
                                 "A statement without a WCAG level is not actionable.",
                                 "State the target (usually WCAG 2.2 AA) and whether the site partially or fully conforms.", 4, 1))
        findings.append(_finding("statement.date", "statement", "The statement has a recent review date",
                                 "pass" if st.review_date else "warn", 1,
                                 f"Review date: {st.review_date or 'not found'}",
                                 "A statement without a date cannot be trusted or audited.",
                                 "Add the date of the last review and review it at least annually.", 3, 1))
        findings.append(_finding("statement.gaps", "statement", "Known gaps are disclosed",
                                 "pass" if st.gaps else "warn", 1,
                                 "Known limitations: " + ("disclosed" if st.gaps else "not mentioned"),
                                 "Honest disclosure of gaps is expected and reduces legal risk.",
                                 "List the known inaccessible areas and the workaround or timeline.", 3, 2))
    else:
        for cid, title, why, fix in (
            ("statement.found", "An accessibility statement is published",
             "The EAA expects a public statement; buyers and regulators ask for it.",
             "Publish /accessibility with conformance, gaps, contact and redress."),
            ("statement.conformance", "The statement declares a conformance level",
             "A target level is the basis of the review.", "State WCAG 2.2 AA (or the level you are working towards)."),
            ("statement.date", "The statement has a recent review date",
             "Undated statements are not credible.", "Add a review date once published."),
            ("statement.gaps", "Known gaps are disclosed",
             "Disclosure is expected.", "List known gaps with workarounds."),
        ):
            findings.append(_finding(cid, "statement", title, "fail", 2, "No accessibility statement page was found.",
                                     why, fix, 4, 2))
    contacts = []
    for p in pages:
        contacts += p.emails[:1] + p.phones[:1]
    has_feedback_link = any(
        re.search(r"(?i)(accessib|contact|feedback|обратн|контакт)", (l.text or "") + " " + (l.href or ""))
        for p in pages for l in p.links
    )
    findings.append(_finding("eaa.feedback", "contact", "A feedback route for accessibility issues is visible",
                             "pass" if (contacts or has_feedback_link) else "fail", 2,
                             f"Contacts: {', '.join(dict.fromkeys(contacts))[:80] or 'none found'}"
                             + (" · feedback link: yes" if has_feedback_link else ""),
                             "Users must be able to report an accessibility barrier and request an alternative.",
                             "Add an accessibility feedback email/form and state the response time.", 4, 1,
                             '<a href="mailto:access@example.com">Report an accessibility issue</a>'))
    ecommerce = any("cart" in (p.url or "").lower() or "checkout" in (p.url or "").lower()
                    or "add to cart" in (p.text or "").lower() for p in pages)
    if ecommerce:
        findings.append(_finding("eaa.scope", "statement", "E-commerce scope identified", "info", 0.5,
                                 "Cart/checkout signals found; the EAA applies to e-commerce services.",
                                 "E-commerce is explicitly in scope of the EAA.",
                                 "Prioritise the checkout flow in the remediation plan.", 3, 1))
    cats: List[Category] = []
    for key, name, weight, bench in CATEGORY_DEFS:
        group = [f for f in findings if f.category == key]
        if not group:
            continue
        tw = sum(f.weight for f in group)
        score = sum(f.score * f.weight for f in group) / tw if tw else 100
        cats.append(Category(key, name, weight, round(score, 1), bench, group))
    active = sum(c.weight for c in cats)
    overall = sum(c.score * c.weight for c in cats) / active if active else 0
    return Report(domain, final, started, site.duration_s, pages, findings, cats, round(overall, 1),
                  grade_for(overall), st, ecommerce, site.warnings,
                  {"pages": len(pages), "url": final})
