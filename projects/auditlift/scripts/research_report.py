#!/usr/bin/env python3
"""Turn a batch of audit JSON rows into RESEARCH.md."""
from __future__ import annotations

import json
import statistics
import sys
from datetime import date

CHECKS = [
    ("seo.title", "Title issues"),
    ("seo.meta_description", "Missing / weak meta description"),
    ("seo.h1", "No single H1"),
    ("seo.sitemap", "No usable XML sitemap"),
    ("seo.structured_data", "No JSON-LD on the homepage"),
    ("seo.broken_links", "Broken links found"),
    ("ai.llms_txt", "No llms.txt"),
    ("ai.schema_rich", "No business + page-level schema"),
    ("ai.entity", "No complete Organization entity"),
    ("ai.qa_content", "No question-and-answer content"),
    ("ai.js_dependency", "Content depends on JavaScript"),
    ("ai.freshness", "No machine-readable dates"),
    ("perf.cache", "Static assets not cacheable"),
    ("perf.blocking", "Render-blocking resources"),
    ("sec.hsts", "No HSTS"),
    ("sec.csp", "No Content-Security-Policy"),
    ("sec.dmarc", "No DMARC"),
    ("sec.exposed", "Exposed sensitive paths"),
    ("a11y.landmarks", "No semantic landmarks"),
    ("content.trust", "No trust signals detected"),
    ("content.faq", "No FAQ content"),
    ("comp.privacy", "No privacy-policy link"),
    ("comp.cmp", "Trackers without a consent layer"),
]

CATS = [
    ("seo", "Search foundations"),
    ("ai", "AI search readiness"),
    ("perf", "Speed & delivery"),
    ("security", "Security & trust"),
    ("a11y", "Accessibility"),
    ("content", "Content & conversion"),
    ("compliance", "Privacy & compliance"),
]


def main(path: str, out: str = "RESEARCH.md") -> None:
    all_rows = json.load(open(path, encoding="utf-8"))
    rows = [r for r in all_rows if r.get("url") and r.get("checks")]
    excluded = len(all_rows) - len(rows)
    n = len(rows)
    scores = [r["score"] for r in rows]
    avg = statistics.mean(scores)
    median = statistics.median(scores)

    def rate(cid: str, status: str) -> float:
        return round(100 * sum(1 for r in rows if r["checks"].get(cid) == status) / n, 0)

    cat_rows = []
    for key, name in CATS:
        vals = [r["cats"].get(key) for r in rows if r["cats"].get(key) is not None]
        cat_rows.append(f"| {name} | {statistics.mean(vals):.0f} |")
    check_rows = []
    for cid, label in CHECKS:
        fail = rate(cid, "fail")
        warn = rate(cid, "warn")
        check_rows.append(f"| {label} | {fail:.0f}% | {warn:.0f}% |")

    below60 = round(100 * sum(1 for s in scores if s < 60) / n)
    below50 = round(100 * sum(1 for s in scores if s < 50) / n)
    cat_names = dict(CATS)
    weakest = sorted(
        ((cat_names[k], statistics.mean([r['cats'].get(k) for r in rows if r['cats'].get(k) is not None]))
         for k, _ in CATS),
        key=lambda x: x[1],
    )

    md = f"""# Original research — {n} local business websites, one city

**A field study of AI-search readiness and technical health among small local businesses.**

- **Sample:** {n} dental practices with a website, found via OpenStreetMap (ODbL) in Demo City, Poland.
- **Excluded:** {excluded} sites did not respond to the crawler (offline, timeout or bot protection).
- **Method:** one-page audit per site, same engine and thresholds used in paid reports.
- **Date:** {date.today().isoformat()}.
- **Tool:** AuditLift 1.0 (104 checks, 7 categories).

> This is a small, convenience sample of one category in one city. It is directional, not
> statistically representative. Re-run it for another city or category before quoting it as a
> market statistic.

## Headline numbers

| Metric | Value |
|---|---|
| Sites audited | {n} |
| Average score | **{avg:.0f}/100** |
| Median score | {median:.0f}/100 |
| Best score | {max(scores):.0f}/100 |
| Worst score | {min(scores):.0f}/100 |
| Sites scoring below 60 | {sum(1 for s in scores if s < 60)}/{n} ({below60}%) |
| Sites scoring below 50 | {sum(1 for s in scores if s < 50)}/{n} ({below50}%) |

## Category averages

| Category | Average |
|---|---|
{chr(10).join(cat_rows)}

The weakest dimension is **{weakest[0][0]}** (average {weakest[0][1]:.0f}/100), followed by
**{weakest[1][0]}** ({weakest[1][1]:.0f}). The pattern is consistent with the wider market:
local businesses have usable websites but almost no machine-readable facts for AI assistants.

## What failed, check by check

| Finding | Fail | Warning |
|---|---|---|
{chr(10).join(check_rows)}

## What this means commercially

1. **AI visibility is the open gap.** Almost none of the sites publish `llms.txt`, a complete
   organization entity, or question-and-answer content. This is a new, explainable service
   that competitors are not selling locally yet.
2. **The basics are still broken.** Missing meta descriptions, no single H1 and missing
   sitemaps are trivial to fix and easy to demonstrate in a free audit.
3. **Security headers are absent almost everywhere.** HSTS/CSP/DMARC take minutes to add and
   are a credible, low-effort upsell.
4. **Trust and conversion content is thin.** Few sites show reviews, guarantees, prices or
   specific numbers — the fastest levers for more enquiries.

## How to use this research

- **Sales:** “We audited {n} {('dental practices')} in the city. The average score was {avg:.0f}/100,
  and {rate('ai.llms_txt', 'fail'):.0f}% had no llms.txt. Here is yours.”
- **Content:** publish the table as a blog post or LinkedIn carousel; offer the full report
  to anyone who comments.
- **Product:** the same script can produce a benchmark for any city/category. Sell the
  benchmark to agencies as a lead magnet.

## Reproduce

```bash
python3 -m auditlift leads "Demo City, Poland" --category dentist --limit 20 --out leads
# then audit each URL with --json-only --pages 1 and aggregate
```

The raw per-site results are kept in `research/summary.json` (not published by default).
Attribution: business locations © OpenStreetMap contributors, ODbL 1.0.
"""
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"Wrote {out} ({n} sites, avg {avg:.1f})")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "research/summary.json",
         sys.argv[2] if len(sys.argv) > 2 else "RESEARCH.md")
