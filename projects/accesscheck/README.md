# AccessCheck

**EAA / WCAG readiness reviews with a ready-to-publish accessibility statement — a $199–399 product.**

The European Accessibility Act applies from **28 June 2025** to many consumer-facing services,
including e-commerce. Most SMB sites have no accessibility statement and fail basic WCAG checks.
AccessCheck produces a scored report, a WCAG-mapped roadmap and a statement template pre-filled
with the gaps it found.

```
$ python3 -m accesscheck check https://acme.com
  Score: 63/100  Grade: D  Critical: 5  Statement: missing
  Report: reports/acme.com-20261205-0733/report.html
  Fixes:  reports/acme.com-20261205-0733/fixes
```

## What it checks

- **Statement:** exists, conformance level, review date, known gaps, contact, redress.
- **Structure:** headings, landmarks, links, skip link, tables, focus order, ARIA, language.
- **Perceivable:** alt text, form labels, iframes, zoom, autocomplete.
- **Feedback:** a visible route to report an accessibility barrier.
- **Scope:** e-commerce/cart signals that put the site in EAA scope.

Each finding is mapped to a WCAG 2.2 success criterion with evidence and a concrete fix.

## Deliverables

```
reports/<domain>-<timestamp>/
├── report.html                      # client-ready interactive report
├── report.pdf                       # branded PDF
├── report.json
└── fixes/
    ├── accessibility-statement.html # template pre-filled with detected gaps
    ├── wcag-roadmap.csv             # prioritised, WCAG-mapped fix list
    └── README-EAA.md                # deployment and disclaimer
```

## Quick start

```bash
cd projects/accesscheck
python3 -m accesscheck check https://example.com
python3 -m accesscheck quick https://example.com      # one-page outreach report
python3 -m accesscheck doctor
```

## Monetisation

| Offer | Price |
|---|---|
| Free check | $0 |
| **EAA Readiness** | **$199** |
| EAA Complete (statement + fix pack + re-review) | **$399** |
| Monitoring / re-review | **$99/mo** |
| Agency white-label | **$299/mo** |
| Implementation | **$499–1,500** |

See `sales/` for pricing, cold email, a Fiverr gig and objection handling.

## Important limitations

- Static review of public HTML. **No rendered contrast, keyboard or screen-reader testing.**
- This is a readiness review, **not a WCAG certification or legal advice**.
- The statement is a template; it must be reviewed and localised before publishing.
- Never claim “EAA compliant” based on this report alone.

## Relationship to AuditLift

AccessCheck reuses AuditLift's crawler, extractor and static a11y checks from
`projects/auditlift`, and its flat-ODF PDF builder. Both projects must be present for PDF output;
HTML still works without AuditLift.

## Tests

```bash
python3 tests/run_tests.py
```

3 tests cover the full review against a local fixture, statement detection, statement
generation and the fix pack.
