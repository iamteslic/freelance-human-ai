"""Scoring, benchmarks and narrative generation."""
from __future__ import annotations

from typing import Dict, List

from .analyze import ai as ai_mod
from .analyze import a11y as a11y_mod
from .analyze import compliance as comp_mod
from .analyze import content as content_mod
from .analyze import perf as perf_mod
from .analyze import security as sec_mod
from .analyze import seo as seo_mod
from .models import AuditResult, CategoryScore, Check, grade_for

CATEGORIES = [
    ("seo", "Search foundations", 0.22, 62.0),
    ("ai", "AI search readiness", 0.20, 28.0),
    ("perf", "Speed & delivery", 0.14, 48.0),
    ("security", "Security & trust", 0.16, 35.0),
    ("a11y", "Accessibility", 0.09, 55.0),
    ("content", "Content & conversion", 0.12, 58.0),
    ("compliance", "Privacy & compliance", 0.07, 42.0),
]

CATEGORY_NAMES = {k: n for k, n, _, _ in CATEGORIES}
CATEGORY_BENCH = {k: b for k, _, _, b in CATEGORIES}


def analyse(site, opts) -> AuditResult:
    checks: List[Check] = []
    checks += seo_mod.run(site, opts)
    if opts.audit_ai:
        checks += ai_mod.run(site, opts)
    checks += perf_mod.run(site, opts)
    if opts.audit_security:
        checks += sec_mod.run(site, opts)
    if opts.audit_a11y:
        checks += a11y_mod.run(site, opts)
    checks += content_mod.run(site, opts)
    if opts.audit_compliance:
        checks += comp_mod.run(site, opts)

    ok_pages = [p for p in site.pages if p.ok]
    if not ok_pages:
        note = site.warnings[0] if site.warnings else "No HTML page could be fetched from the target."
        checks = [Check(
            id="audit.reachable", category="seo",
            title="The website could be reached and analysed",
            status="fail", weight=5.0,
            evidence=note,
            why="Every other finding depends on reading the live site. Without a response, a score would be misleading.",
            fix="Confirm the URL and that the site is online. If it blocks bots, allow the audit user agent or run the audit from another network.",
            impact=5, effort=1,
        )]
        cats: List[CategoryScore] = []
        return AuditResult(
            target=site.target, final_url=site.final_url or site.target,
            started_at=site.started_at, duration_s=site.duration_s,
            pages=site.pages, checks=checks, categories=cats,
            overall=0.0, grade="F",
            benchmarks={k: b for k, _, _, b in CATEGORIES},
            tech=site.tech, dns=site.dns, tls=site.tls, robots=site.robots,
            robots_ai=site.robots_ai, sitemap_urls=site.sitemap_urls,
            llms_txt=site.llms_txt, security_txt=site.security_txt,
            broken_links=site.broken_links, resources=site.resources,
            page_count=len(site.pages), request_count=site.request_count,
            warnings=site.warnings,
            meta={"unreachable": True, "target_input": site.target,
                  "email_auth": site.email_auth, "company": opts.company,
                  "contact": opts.contact, "notes": opts.notes},
        )

    seen = set()
    unique: List[Check] = []
    for c in checks:
        if c.id in seen:
            continue
        seen.add(c.id)
        unique.append(c)
    checks = unique

    cats: List[CategoryScore] = []
    for key, name, weight, bench in CATEGORIES:
        group = [c for c in checks if c.category == key]
        if not group:
            continue
        total_w = sum(c.weight for c in group)
        score = sum(c.score * c.weight for c in group) / total_w if total_w else 100.0
        cats.append(CategoryScore(key=key, name=name, weight=weight, score=round(score, 1),
                                  benchmark=bench, checks=group))

    active_weight = sum(c.weight for c in cats)
    overall = sum(c.score * c.weight for c in cats) / active_weight if active_weight else 0.0

    result = AuditResult(
        target=site.target,
        final_url=site.final_url,
        started_at=site.started_at,
        duration_s=site.duration_s,
        pages=site.pages,
        checks=checks,
        categories=cats,
        overall=round(overall, 1),
        grade=grade_for(overall),
        benchmarks={k: b for k, _, _, b in CATEGORIES},
        tech=site.tech,
        dns=site.dns,
        tls=site.tls,
        robots=site.robots,
        robots_ai=site.robots_ai,
        sitemap_urls=site.sitemap_urls,
        llms_txt=site.llms_txt,
        security_txt=site.security_txt,
        broken_links=site.broken_links,
        resources=site.resources,
        page_count=len(site.pages),
        request_count=site.request_count,
        warnings=site.warnings,
        meta={
            "email_auth": site.email_auth,
            "ads_txt": site.ads_txt,
            "placeholder": site.placeholder,
            "blocked": site.blocked,
            "http_fallback": site.http_fallback,
            "company": opts.company,
            "contact": opts.contact,
            "notes": opts.notes,
            "max_pages": opts.max_pages,
            "target_input": site.target,
            "home_redirects": site.meta.get("home_redirects", 0),
            "soft404": site.meta.get("soft404"),
            "exposures": site.meta.get("exposures", []),
        },
    )
    return result


def failing_by_category(result: AuditResult) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for c in result.checks:
        if c.status in ("fail", "warn"):
            out[c.category] = out.get(c.category, 0) + 1
    return out


def headline(result: AuditResult) -> str:
    """One-sentence verdict used on the cover and in outreach."""
    if (result.meta or {}).get("unreachable"):
        return "The site could not be reached or read — no score can be trusted yet."
    gross = result.grade
    if result.overall >= 80:
        base = "strong technical foundation"
    elif result.overall >= 65:
        base = "solid base with costly gaps"
    elif result.overall >= 50:
        base = "significant revenue leaks"
    else:
        base = "major, fixable problems"
    weakest = min(result.categories, key=lambda c: c.score) if result.categories else None
    if weakest:
        return f"{gross} ({result.overall}/100): {base}, weakest in {weakest.name.lower()}."
    return f"{gross} ({result.overall}/100): {base}."


def exec_summary(result: AuditResult, brand) -> List[str]:
    if (result.meta or {}).get("unreachable"):
        note = result.warnings[0] if result.warnings else "No response was received from the site."
        return [
            f"The audit could not read any page from {result.final_url or result.target}. {note}",
            "A score would be misleading, so no category scores are reported. Common causes are a typo "
            "in the domain, a site that is offline, a firewall or bot-protection layer, or a DNS problem.",
            "Check that the site loads in a normal browser, then re-run the audit. If it loads for you but "
            "not for the audit, allow the audit user agent or run it from another network.",
        ]
    paras: List[str] = []
    strong = [c for c in result.categories if c.score >= c.benchmark + 8]
    weak = sorted(result.categories, key=lambda c: c.score)[:3]
    fails = [c for c in result.checks if c.status == "fail"]

    paras.append(
        f"We audited {result.page_count} page(s) on {result.final_url or result.target} across seven dimensions: "
        f"search foundations, AI search readiness, speed, security, accessibility, content and compliance. "
        f"The site scores {result.overall}/100 ({result.grade}), against an SMB benchmark of "
        f"{sum(c.benchmark * c.weight for c in result.categories):.0f}/100. "
        f"The audit recorded {len(result.checks)} checks and {len(fails)} outright failures."
    )

    if weak:
        parts = []
        for c in weak:
            gap = c.score - c.benchmark
            direction = f"{abs(gap):.0f} points {'above' if gap >= 0 else 'below'} the benchmark"
            parts.append(f"{c.name} ({c.score}/100, {direction})")
        paras.append(
            "The largest opportunities are " + "; ".join(parts) + ". "
            + (f"Strengths already in place: {', '.join(c.name for c in strong)}. " if strong else "")
            + "Fixing the top five actions below is usually achievable inside two weeks."
        )

    qw = result.quick_wins[:5]
    if qw:
        paras.append(
            "Highest-leverage fixes right now: "
            + "; ".join(f"{c.title.lower()} ({c.evidence.split('.')[0][:80]})" for c in qw[:3])
            + ". Each item in this report includes the exact change to make, so it can be handed straight to a developer."
        )

    ai_cat = result.category("ai")
    if ai_cat:
        if ai_cat.score < 40:
            paras.append(
                "The AI-search score is the most urgent commercial finding: assistants such as ChatGPT, "
                "Claude, Perplexity and Google AI Overviews have little machine-readable material to cite. "
                "This is not a redesign — it is a set of files, schema blocks and answer-first passages that can be "
                "published quickly and measured."
            )
        elif ai_cat.score < 65:
            paras.append(
                "AI-search readiness is partial: some machine-readable signals exist, but coverage is inconsistent. "
                "Completing the entity, FAQ and llms.txt work would make the business citable across assistants."
            )
        else:
            paras.append(
                "AI-search readiness is a genuine competitive advantage here. The priority is to keep facts, "
                "dates and schema in sync as the site changes."
            )
    return paras


def projected(result: AuditResult, n: int = 5) -> Dict[str, object]:
    """What the score becomes if the top-N quick wins are fixed."""
    top = result.quick_wins[:n]
    ids = {c.id for c in top}
    total_w = 0.0
    total = 0.0
    for cat in result.categories:
        w = sum(c.weight for c in cat.checks)
        if not w:
            continue
        score = sum((100.0 if c.id in ids else c.score) * c.weight for c in cat.checks) / w
        total += score * cat.weight
        total_w += cat.weight
    new = round(total / total_w, 1) if total_w else result.overall
    return {"score": new, "delta": round(new - result.overall, 1), "checks": top}


def projected_categories(result: AuditResult, n: int = 5) -> List[Dict[str, object]]:
    ids = {c.id for c in result.quick_wins[:n]}
    out = []
    for cat in result.categories:
        w = sum(c.weight for c in cat.checks)
        if not w:
            continue
        new = sum((100.0 if c.id in ids else c.score) * c.weight for c in cat.checks) / w
        if new > cat.score + 0.5:
            out.append({"key": cat.key, "name": cat.name, "old": cat.score, "new": round(new, 1)})
    return out


def roadmap(result: AuditResult) -> List[Dict[str, object]]:
    qw = [c for c in result.quick_wins if c.effort <= 2][:7]
    mid = [c for c in result.quick_wins if 2 < c.effort <= 3][:7]
    strategic = [c for c in result.quick_wins if c.effort >= 4][:6]
    return [
        {"label": "This week", "sub": "Low effort, high impact", "items": qw},
        {"label": "Next 30 days", "sub": "Structural fixes", "items": mid},
        {"label": "Next 90 days", "sub": "Compounding advantages", "items": strategic},
    ]
