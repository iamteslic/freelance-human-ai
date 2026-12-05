# Portfolio strategy and market scan

Updated: 2026-12-05 · Operator: solo, zero capital, local machine

## Selection filter

A candidate becomes an MVP only if it passes all five:

1. **Painful and measurable** — the buyer already feels the cost.
2. **Zero marginal cost** — public data or local compute; no paid API, no inventory.
3. **Forwardable artifact** — a PDF/HTML report or a file the buyer can hand to a developer.
4. **Recurring angle** — monitoring, re-audit or white-label.
5. **One-conversation sale** — a solo operator can explain and deliver it.

## Scanned areas (working notes)

| Area | Demand | Buildability here | Monetisation | Risks | Verdict |
|---|---|---|---|---|---|
| Website health + AI readiness | High, urgent | High | $49–299 | crowded tools, but SMB gap | **Built: AuditLift** |
| Email deliverability / domain trust | High (invoices go to spam) | High: DNS only | $49 + $19–49/mo | needs clear explanation, DNSBL limits | **Build: MailHealth** |
| Brand / lookalike-domain monitoring (CT logs) | Medium | High: crt.sh public | $29–99/mo | SMB awareness low; enterprise competitors | Pipeline |
| Website uptime / SSL / content-change monitoring | Medium | High | $9–29/mo | commoditised, needs scheduler/email | **Built: UptimeWatch** |
| Accessibility compliance (EAA) | High in EU | Medium (static only) | $99–499 | legal liability claims; needs manual review | **Built: AccessCheck** |
| Local lead lists / enrichment | Medium | High: OSM | $29–99/list | privacy, deliverability, competition | **Built: LeadForge** |
| Invoice/receipt extraction | High | Low without OCR models | $29–99/mo | accuracy, document privacy | Skip for now |
| AI chatbot for SMB sites | High | Low without LLM API/hosting | $99/mo | API cost, support burden | Skip |
| Niche directories / SEO sites | Medium | Medium | ads/leads | slow, needs domain/hosting | Later |
| Digital templates / prompt packs | Low–medium | High | $19–79 | low trust, refunds | Later |
| Public tender / grant alerts | Medium | Medium (source-dependent) | $29–99/mo | data access, localisation | Research later |

## Chosen second product: MailHealth

**Problem.** A business sends quotes, invoices and support email. If SPF, DKIM, DMARC or
blacklist status is broken, those emails silently land in spam. The owner blames “the email
provider” and loses money without seeing it.

**Why it fits the filter**

- Measurable from DNS alone — no login, no API key, no scraping.
- A one-page report is easy to understand: “your domain can be spoofed; Gmail may reject you”.
- The fixes are exact DNS records, like AuditLift's fix pack.
- Recurring: domains drift, certificates expire, blacklists change.
- Buyer: any SMB, agency, e-commerce store, clinic, law firm — plus every AuditLift client.

**Offer ladder**

| Tier | Price | Scope |
|---|---|---|
| Free check | $0 | Score + top 3 issues |
| Starter | $49 | Full PDF, DNS records, blacklist scan, 30-day re-check |
| Monitoring | $19–49/mo | Monthly re-check + change alerts + white-label report |
| Agency | $199/mo | Unlimited domains, white-label |

**Distribution.** Same channels as AuditLift: Fiverr/Upwork, cold email with a free one-pager,
agency white-label, and cross-sell to every AuditLift client.

**Technical scope (MVP)**

- MX, SPF (syntax, mechanisms, DNS lookup count, `all` policy)
- DKIM selector discovery + key presence (common selectors)
- DMARC (policy, alignment, reporting, pct)
- MTA-STS, TLS-RPT, BIMI
- DNSSEC
- DNSBL / URIBL checks (Spamhaus, Barracuda, etc.)
- Domain age via WHOIS (optional)
- Score, findings, exact DNS fixes
- HTML + PDF report, one-page quick report
- CLI + web app + tests + sales kit

## Pipeline after MailHealth

1. **DomainWatch** — brand/lookalike domains from Certificate Transparency + DNS.
2. **UptimeWatch** — HTTP status, latency, SSL expiry, content hash, daily digest.
3. **Accessibility add-on** — EAA-focused report for EU public-sector suppliers.
4. **Local benchmark reports** — sell city/category AI-readiness rankings to agencies.

## Economics

All products share the same cost base: this machine, public data, LibreOffice, Python.
Marginal cost per report ≈ $0. Gross margin >95% before time. The constraint is distribution,
so every product ships with a sales kit and a lead source, not just code.

## Decision gates

- After 20 paid audits or $1,000 revenue: double down on the best product, pause the rest.
- If a product gets no replies after 200 targeted touches: change ICP or kill it.
- Never run more than two active products at once; finish the sales loop before adding code.
