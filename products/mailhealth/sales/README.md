# MailHealth sales kit

## The 30-minute launch

1. Run a free check on your own domain and a competitor's:

   ```bash
   python3 -m mailhealth check yourdomain.com
   python3 -m mailhealth quick prospect.com --out reports
   ```

2. Publish a Fiverr gig from `fiverr-gigs.md`.
3. Send 20 emails from `cold-email.md`, each with one specific DNS finding.
4. Offer the $49 report; upsell the $99 implementation review and $29/month monitoring.

## Who buys

- Clinics, law firms, accountants, contractors — anyone who sends quotes and invoices.
- E-commerce stores whose order emails land in spam.
- Agencies that manage client domains and want a white-label audit.
- Every existing AuditLift client (cross-sell).

## The one-sentence pitch

> “Your domain has no DMARC record, so anyone can send an invoice as your company. I'll send
> you the exact DNS record and a report that proves it — $49.”

## Files

| File | Use |
|---|---|
| `pricing.md` | Packages and add-ons |
| `fiverr-gigs.md` | Marketplace listing copy |
| `cold-email.md` | Sequences in EN/PL/RU |
| `objections.md` | Answers to the usual pushback |
| `clients.example.csv` | Monitoring list template |

## Rules

- Public DNS only; never claim to have tested inbox placement.
- Never send a report you have not opened and sanity-checked.
- Include identity and an opt-out in cold email; honour it immediately.
- Do not promise deliverability or rankings — promise measurement, fixes and a re-check.
