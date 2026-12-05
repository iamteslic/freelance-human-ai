# MailHealth — product notes

## What it measures

- **Authentication:** SPF syntax, mechanisms, DNS lookup budget and `all` policy; DKIM selector
  discovery, key length and revoked keys; DMARC presence and reporting.
- **Enforcement:** DMARC policy (`none`/`quarantine`/`reject`), `pct`, `adkim`/`aspf`, `sp`.
- **Infrastructure:** MX, MTA-STS, TLS-RPT, DNSSEC.
- **Reputation:** public DNSBLs, BIMI, domain age via RDAP.

## What it does not measure

Inbox placement, content filtering, sending history, SMTP TLS in practice (port 25 is often
blocked), DMARC aggregate reports (rua ingestion is a future feature).

## Scoring

Each check has a weight and a status (pass 100, warn 55, fail 0, info ignored). Category score
is the weighted average; overall is the weighted average of four categories (auth 40%,
enforcement 20%, infrastructure 20%, reputation 20%).

## Fix pack

- `spf.txt` — one record suggestion based on the detected provider.
- `dmarc.txt` — monitoring record + enforced variant.
- `dkim.txt` — selector template.
- `mta-sts.txt` — TXT + HTTPS policy file.
- `tls-rpt.txt`, `bimi.txt`.
- `README-DNS.md` — deployment order and verification commands.

## Why it is credible

Every claim is a public DNS fact with the record shown. The client can verify it in seconds
with `dig`. That is the same trust mechanism AuditLift uses for website evidence.
