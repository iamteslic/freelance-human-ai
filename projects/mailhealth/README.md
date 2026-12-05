# MailHealth

**Email deliverability & domain trust audits — a $49 product you can sell tomorrow.**

MailHealth checks the public DNS of a domain and answers one question:

> Can anyone send email as this business, and will its own invoices reach the inbox?

It produces a scored HTML/PDF report with the exact DNS records to fix: SPF, DKIM, DMARC,
MTA-STS, TLS-RPT, BIMI and DNSSEC, plus public blacklist checks.

```
$ python3 -m mailhealth check acme.com
  Score: 57/100  Grade: E  Critical: 2  Warnings: 5
  Report: reports/acme.com-20261205-0603/report.html
  PDF:    reports/acme.com-20261205-0603/report.pdf
  DNS fixes: reports/acme.com-20261205-0603/fixes
```

## Why it sells

- **The pain is concrete:** a missing DMARC record means anyone can spoof the domain and ask
  customers to pay a fake invoice. A broken SPF means the business's own quotes go to spam.
- **The evidence is public:** DNS records are verifiable in seconds. No login, no mailbox
  access, no scraping.
- **The fix is a file:** the report ships the exact records and a deployment order.
- **It is recurring:** DNS drifts, certificates change, blacklists move. A monthly re-check is
  an easy $29/month.
- **It cross-sells:** every AuditLift client is a MailHealth prospect and vice versa.

## Quick start

Requirements: Python 3.10+, `dig`, LibreOffice for PDF (optional), `requests`.

```bash
cd projects/mailhealth
python3 -m mailhealth doctor
python3 -m mailhealth check example.com
xdg-open reports/example.com-*/report.html
```

One-page outreach report:

```bash
python3 -m mailhealth quick acme.com --out reports
```

Local web app:

```bash
python3 -m mailhealth serve --port 8090
# http://127.0.0.1:8090
```

Recurring monitoring:

```bash
cp sales/clients.example.csv clients.csv   # domain,company,email
python3 -m mailhealth monitor clients.csv --out reports/monitor
# → per-domain PDFs + progress email drafts + summary
```

## Checks (17)

| Category | Checks |
|---|---|
| Authentication | SPF present/valid/lookups/all policy, DKIM selectors and key strength, DMARC present/reporting |
| Policy enforcement | DMARC policy, pct, alignment, subdomain coverage |
| Infrastructure | MX, MTA-STS, TLS-RPT, DNSSEC |
| Reputation | public DNSBLs, BIMI, domain age |

Each finding contains evidence, why it matters, what to do and a copy-paste DNS record.

## Outputs

```
reports/<domain>-<timestamp>/
├── report.html      # self-contained, print-ready
├── report.pdf       # branded PDF
├── report.json      # machine-readable results
└── fixes/           # spf.txt, dmarc.txt, dkim.txt, mta-sts.txt, tls-rpt.txt, README-DNS.md
```

## White-label

Edit `brand.json` (name, colour, email, website, phone, address, CTA). The HTML/PDF report,
landing page and email drafts use it. This is what the $199/month agency tier resells.

## Monetisation

| Offer | Price |
|---|---|
| Free check | $0 (score + top 3 issues) |
| Starter | **$49** one-off |
| Pro + walkthrough + re-check | **$99** |
| Monitoring | **$29/mo** |
| Agency white-label | **$199/mo** |

See `sales/` for pricing, gig copy, cold email, objections and the client list template.

## Honest limitations

- Public DNS only. Inbox placement, content filtering and sending reputation are not measured.
- DKIM selectors are discovered from common names; a valid unpublished selector may be missed.
- Blacklist queries can be rate-limited by the provider.
- Domain age is best-effort via RDAP.
- Reports are diagnostics, not a guarantee of deliverability or legal compliance.

## Tests

```bash
python3 tests/run_tests.py
```

12 tests cover SPF/DMARC/DKIM parsing, scoring, no-mail domains, HTML escaping and the fix pack.

## Relationship to AuditLift

MailHealth reuses AuditLift's flat-ODF PDF builder when both projects are present
(`projects/auditlift`). If it is missing, HTML reports still work and PDF generation is skipped.
