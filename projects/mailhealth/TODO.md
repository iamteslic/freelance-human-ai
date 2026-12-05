# MailHealth TODO

## Done
- [x] DNS collection (MX, TXT, DS, CAA, DKIM selectors, RDAP domain age)
- [x] SPF parser: mechanisms, qualifiers, lookup budget, multiple records
- [x] DMARC parser: policy, pct, alignment, reporting, subdomain
- [x] DKIM parser: selectors, key strength, revoked keys
- [x] MTA-STS, TLS-RPT, BIMI, DNSSEC, DNSBL checks
- [x] 17 checks, 4 weighted categories, score/grade
- [x] HTML report, PDF report (AuditLift ODF builder), DNS fix pack
- [x] One-page quick report (HTML + PDF)
- [x] CLI: check, quick, monitor, serve, doctor
- [x] Local web app with job queue and rate limit
- [x] Tests: 12 passing
- [x] Samples: example.com, a local business, Google Workspace
- [x] Sales kit: pricing, gig, cold email, objections, client CSV

## Next
- [ ] Make brand/contact configurable via `brand.json` (currently constants in `report.py`)
- [ ] Add job persistence to the web app
- [ ] Add a static landing export command
- [ ] Add DMARC report ingestion (rua) for real failure visibility
- [ ] Add SMTP STARTTLS check where port 25 is available
- [ ] Add a white-label mode for agencies
- [ ] Add a monthly automation script for monitoring
- [ ] Add screenshots to `docs/`
- [ ] Cross-sell block in AuditLift reports
- [ ] Localise landing into PL/RU
