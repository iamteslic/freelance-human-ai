# Original research — 25 local business websites, one city

**A field study of AI-search readiness and technical health among small local businesses.**

- **Sample:** 25 dental practices with a website, found via OpenStreetMap (ODbL) in Demo City, Poland.
- **Excluded:** 0 sites did not respond to the crawler (offline, timeout or bot protection).
- **Method:** one-page audit per site, same engine and thresholds used in paid reports.
- **Date:** 2026-12-05.
- **Tool:** AuditLift 1.0 (104 checks, 7 categories).

> This is a small, convenience sample of one category in one city. It is directional, not
> statistically representative. Re-run it for another city or category before quoting it as a
> market statistic.

## Headline numbers

| Metric | Value |
|---|---|
| Sites audited | 25 |
| Average score | **63/100** |
| Median score | 58/100 |
| Best score | 83/100 |
| Worst score | 52/100 |
| Sites scoring below 60 | 13/25 (52%) |
| Sites scoring below 50 | 0/25 (0%) |

## Category averages

| Category | Average |
|---|---|
| Search foundations | 69 |
| AI search readiness | 37 |
| Speed & delivery | 83 |
| Security & trust | 65 |
| Accessibility | 87 |
| Content & conversion | 44 |
| Privacy & compliance | 72 |

The weakest dimension is **AI search readiness** (average 37/100), followed by
**Content & conversion** (44). The pattern is consistent with the wider market:
local businesses have usable websites but almost no machine-readable facts for AI assistants.

## What failed, check by check

| Finding | Fail | Warning |
|---|---|---|
| Title issues | 4% | 20% |
| Missing / weak meta description | 72% | 0% |
| No single H1 | 60% | 8% |
| No usable XML sitemap | 60% | 0% |
| No JSON-LD on the homepage | 68% | 0% |
| Broken links found | 0% | 0% |
| No llms.txt | 88% | 12% |
| No business + page-level schema | 72% | 16% |
| No complete Organization entity | 84% | 16% |
| No question-and-answer content | 76% | 20% |
| Content depends on JavaScript | 44% | 20% |
| No machine-readable dates | 4% | 84% |
| Static assets not cacheable | 24% | 8% |
| Render-blocking resources | 0% | 64% |
| No HSTS | 96% | 0% |
| No Content-Security-Policy | 64% | 0% |
| No DMARC | 56% | 20% |
| Exposed sensitive paths | 0% | 0% |
| No semantic landmarks | 40% | 12% |
| No trust signals detected | 8% | 88% |
| No FAQ content | 76% | 0% |
| No privacy-policy link | 68% | 0% |
| Trackers without a consent layer | 0% | 24% |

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

- **Sales:** “We audited 25 dental practices in the city. The average score was 63/100,
  and 88% had no llms.txt. Here is yours.”
- **Content:** publish the table as a blog post or LinkedIn carousel; offer the full report
  to anyone who comments.
- **Product:** the same script can produce a benchmark for any city/category. Sell the
  benchmark to agencies as a lead magnet.

## Reproduce

```bash
python3 -m auditlift leads "Demo City, Poland" --category dentist --limit 20 --out leads
# then audit each URL with --json-only --pages 1 and aggregate
```

The raw per-site results were removed from the public repository because they contain business names and URLs.
Attribution: business locations © OpenStreetMap contributors, ODbL 1.0.
