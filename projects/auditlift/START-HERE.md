# START HERE — your money-ready package

You asked for something that can be sold **tomorrow**, with no capital beyond the machine
you already pay for. This folder contains a complete, working business:

**AuditLift** — a white-label website health & AI-readiness audit engine + lead finder +
landing page + sales kit + business plan.

Everything runs locally. No accounts, no APIs, no subscriptions, no push to GitHub.

---

## 1. See it work (2 minutes)

```bash
cd "/home/iamteslic/Загрузки/bussines_idea_plan_solution/projects/auditlift"

# Environment check
python3 -m auditlift doctor

# Audit a site (HTML + PDF + fix pack)
python3 -m auditlift audit https://example.com --pages 1 --company "Demo Client"

# Open the report
xdg-open reports/example.com-*/report.html
```

You now have a branded PDF, an interactive HTML report and a folder of deployable fixes.

---

## 2. Find a real buyer (5 minutes)

```bash
# 20 local businesses with websites, emails and phones
python3 -m auditlift leads "Demo City, Poland" --category dentist --limit 20 --enrich 20

# One-page outreach PDF + a ready-to-send email draft for the first 3
python3 -m auditlift leads "Demo City, Poland" --category dentist --limit 20 \
  --enrich 20 --quick 3 --out leads
```

Open `leads/quick/` for the one-page PDFs and `leads/drafts/` for the emails.
Replace the placeholders in `brand.json` first so your name is on them.

---

## 3. Sell it (today)

| Offer | Price | What you deliver | Where to sell |
|---|---|---|---|
| **Starter audit** | **$49** | 10-page audit, PDF, top findings | Fiverr, Upwork, direct email |
| **Pro audit** | **$99** | 25 pages, fix pack, 30-min call | Fiverr, direct |
| **Agency white-label** | **$299/mo** | Unlimited reports, your branding | Direct outreach to agencies |
| **Implementation** | **$500–2,500** | Apply the fixes, re-audit | Upsell after the audit |
| **Monitoring** | **$49/mo** | Monthly re-audit + progress email | Every audit client |

Ready-to-publish copy:

- `sales/fiverr-gigs.md` — 3 gigs, word for word
- `sales/upwork-proposals.md` — 5 proposals
- `sales/cold-email.md` — sequences in EN / PL / RU / ES
- `sales/linkedin-dm.md` — short DMs
- `sales/objections.md` — 15 answers
- `sales/pricing.md`, `sales/contract-sow.md`, `sales/delivery-checklist.md`
- `sales/gig-images/` — three 1280×769 images for the gigs

---

## 4. Put your brand on it (2 minutes)

```bash
python3 -m auditlift init
# edit brand.json: name, colour, email, phone, website, CTA
python3 -m auditlift audit https://example.com --brand brand.json --company "Client Ltd"
```

Set `"show_powered_by": false` for a fully unbranded agency report.

---

## 5. Get a public demo link (free, no account)

```bash
python3 -m auditlift serve --port 8080
# local: http://127.0.0.1:8080

# public HTTPS URL (downloads cloudflared into ./bin):
bash deploy/tunnel.sh
```

If the tunnel is blocked by the network, use the Dockerfile on any VPS or PaaS
(`deploy/README.md`), or just screen-share the local app on a sales call.

---

## 6. Keep clients with a monthly re-audit

```bash
python3 -m auditlift monitor clients.csv --out reports/monitor --pages 15 --brand brand.json
```

This writes a fresh PDF per client, a summary and a ready-to-send progress email with the
score delta, fixed items and remaining issues. Sell it at **$49/month per client**.

---

## 7. The evidence this sells

We ran the engine on real local businesses. Of 25 dental practices analysed:

- Average overall score: **63/100**
- Average AI-search readiness: **37/100**
- **88%** had no `llms.txt` at all; none had a fully valid one
- **84%** had no complete Organization entity
- **76%** had no question-and-answer content

Full write-up: `RESEARCH.md`. Use it in posts and cold email (the numbers are in
`sales/cold-email.md` and `sales/reddit-posts.md`).

---

## 8. What to read next

| File | Why |
|---|---|
| `BUSINESS_PLAN.md` | market, pricing, unit economics, 30-day plan, risks |
| `README.md` | full product and command reference |
| `RESEARCH.md` | original local-market data for marketing |
| `TODO.md` | what is done and what is next |
| `docs/what-we-check.md` | client-facing methodology |
| `docs/demo-script.md` | 60-second sales demo |
| `docs/api.md` | local API for integrations |
| `deploy/README.md` | local tunnel, Docker, VPS, static hosting |

---

## 9. Guardrails

- The crawler respects `robots.txt`, identifies itself and rate-limits per host.
- It reads public pages only; no logins, no exploitation, no private data.
- Cold outreach must include your identity, address and an opt-out. Use business addresses
  and follow GDPR/CAN-SPAM. Templates are in `sales/cold-email.md`.
- OpenStreetMap data is © OpenStreetMap contributors, ODbL 1.0 — keep the attribution.
- Reports are diagnostics, not legal advice; the PDF says so.
- Nothing is pushed to GitHub. No files outside this folder are modified.

---

## 10. The honest first-week goal

1. Send 20 personalised one-page audits with email drafts.
2. Publish three Fiverr gigs with the provided images and copy.
3. Contact 10 agencies with the white-label offer.
4. Target: **1–3 paid audits ($49–99)** and **1 agency conversation** in week one.

The product is ready. The only remaining variable is outreach volume.
