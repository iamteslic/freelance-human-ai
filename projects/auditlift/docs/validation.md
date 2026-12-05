# Validation notes

The audit engine has been run against real websites in several categories, plus a local
fixture server used by the test suite. This page records what was validated, what was tuned,
and what remains approximate.

## Test coverage

`python3 tests/run_tests.py` runs 18 tests:

- robots.txt wildcard parsing and AI-agent rules
- HTML extraction (titles, schema, headings, links, contact details)
- fix pack generation (robots, llms.txt, schema, sitemap)
- end-to-end audit against a local fixture server
- PDF rendering through LibreOffice
- SSRF / private-host rejection
- badge generation, landing HTML, quick report
- unreachable-site handling (score 0, no fake category scores)
- history storage and re-audit diff
- client CSV parsing for monitoring

## Field runs

- 25 dental practices in Demo City (see `RESEARCH.md`), one page per site.
- Repeated runs on example.com, example.com and a local clinic to test full reports, PDF,
  re-audits and diffs.
- 20+ other local sites during lead-finder development.

## False positives found and fixed

| Issue | Fix |
|---|---|
| robots.txt wildcard check treated any `Disallow: /` in any group as a site-wide block | now parses groups and checks only the `*` group |
| `/llms.txt` returning an HTML soft-404 was counted as “found but malformed” | responses with `text/html` or `<html` are rejected |
| Polish privacy pages (“Polityka prywatności”, RODO) were missed | added PL/DE/ES/RU terms |
| Polish trust signals (“opinie”, “referencje”, “zaufali”) were missed | added multi-language keywords |
| Trackers without a visible CMP were called a hard failure | softened to a warning with “verify” language |
| Public API keys in source were called leaked secrets | softened to a warning |
| Client logos as images made “no trust signals” a hard fail | softened to a warning |
| Unreachable sites received a plausible score from an empty page | now score 0 with a single `audit.reachable` finding |

## Known approximations

- **No headless browser.** JavaScript-rendered content may be undercounted. The report says so
  and flags JS dependency.
- **Core Web Vitals are not field data.** TTFB and asset bytes are measured directly; LCP/INP
  are not.
- **Accessibility is static.** Contrast, focus traps and rendered layout require a browser.
- **Security probes are surface-level.** They check headers, TLS, DNS and common public files;
  they do not test application vulnerabilities.
- **CDN and tech detection are heuristic.** They use headers and HTML signatures, not a
  definitive fingerprint.
- **External link checking is off by default** to keep audits fast and polite.
- **Sample size.** The field study is a convenience sample, not a market statistic.

## How thresholds were chosen

- Titles: 15–65 characters (common SERP truncation range).
- Meta descriptions: 60–165 characters.
- Thin content: under 300 words per page.
- TTFB: pass under 400 ms, warn under 900 ms (warm response).
- CSS+JS: pass under 500 KB, warn under 1.2 MB.
- Alt coverage: pass ≥90%, warn ≥60%.
- Organization entity: pass with 5+ fields including `sameAs`.
- AI crawler access: pass with zero blocked agents, warn with 1–2, fail with 3+.

These are documented in `auditlift/analyze/` and `auditlift/score.py` and can be tuned per
market.

## Reporting a false positive

If a paid report contains a finding that does not match reality:

1. Note the check ID (shown in the appendix).
2. Capture the URL and the evidence.
3. Adjust the threshold or add the missing language pattern.
4. Re-run the audit and compare with `auditlift compare before.json after.json`.

The check ID is the stable interface; the evidence is always shown so the client can verify it.
