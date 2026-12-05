# Portfolio progress

## 2026-12-05 — packaging + second and third MVPs

- Packaged AuditLift into `projects/auditlift` (all code, tests, samples, sales kit, deployment).
- Built **MailHealth** (`projects/mailhealth`): 17 DNS/email checks, SPF/DKIM/DMARC/MTA-STS/
  TLS-RPT/BIMI/DNSSEC/DNSBL, HTML/PDF reports, DNS fix pack, quick one-pager, CLI, web app,
  monitoring, 12 tests, three samples and a sales kit.
- Built **UptimeWatch** (`projects/uptimewatch`): HTTP/TLS/content checks, SQLite history,
  responsive dashboard with add/check-now, alert drafts, CLI, 5 tests and a sales kit.
- Wrote `RESEARCH-2026.md` (EAA, NIS2, e-invoicing, AI Act, lead gen) and `OFFERS.md`
  (Digital Trust bundle, agency retainers, upsell ladder).
- All project test suites pass: AuditLift 18, MailHealth 12, UptimeWatch 5.
- Packaged the whole portfolio into `dist/portfolio-20261205.zip` (4.5 MB) and started demos:
  AuditLift :8100, MailHealth :8090, UptimeWatch :8091.
- Built **AccessCheck** (`projects/accesscheck`): EAA/WCAG readiness review reusing AuditLift,
  statement detection, pre-filled accessibility statement generator, WCAG roadmap, HTML/PDF,
  quick report, local web app, 3 tests, three samples and a sales kit.
- Built **LeadForge** (`projects/leadforge`): OSM discovery + website/email/accessibility scores,
  Digital Trust leaderboard, one-page snapshots, email drafts, 5 tests and a 5-prospect sample.
- Upgraded **LeadForge**: parallel scanning, PDF snapshots, brand.json white-label output.
- Added `site/` — a single static sales page for all five products, three bundles and bundled
  sample reports; ready for Netlify Drop.
- LeadForge leaderboard now includes aggregate KPI cards (averages, % without statement); the
  local web app at `:8093` runs scans in the background and serves the leaderboard/CSV.
