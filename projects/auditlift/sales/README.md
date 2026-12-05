# Sales kit — start here

Everything needed to sell AuditLift today. Replace `[YOUR NAME]`, `[YOUR EMAIL]`,
`[YOUR PHONE]`, `[YOUR CITY]`, `[PRICE]` and `[LINK]` before sending.

## The 60-minute launch

1. **Set your brand** (5 min)

   ```bash
   python3 -m auditlift init
   # edit brand.json: name, colour, email, phone, website, CTA
   ```

2. **Generate three samples** (20 min)

   ```bash
   python3 -m auditlift quick https://example.com --brand brand.json        # one-page outreach PDF
   python3 -m auditlift audit https://example.com --company "Sample Client" --brand brand.json
   python3 -m auditlift leads "Your city" --category dentist --limit 20 --audit 3 --enrich 10
   ```

   Pick the two most visually credible reports and copy them to `samples/`.

3. **Publish on Fiverr** (15 min)

   Copy `fiverr-gigs.md`. Use the PDF screenshots as gig images (render page 1 and 3 to PNG:
   `pdftoppm -png -r 120 -f 1 -l 3 report.pdf gig`).

4. **Send 20 free audits** (20 min)

   Use `cold-email.md`, sequence A. The fastest workflow:

   ```bash
   python3 -m auditlift leads "Your city" --category dentist --limit 30 --enrich 30 \
     --quick 10 --out leads
   ```

   This writes one-page PDFs to `leads/quick/` and ready-to-send emails (`.eml` + `.txt`) to
   `leads/drafts/`. Personalise the first line, attach the PDF, and send. Attach the PDF only
   after the first reply if your spam filters are strict.

   For a stronger hook, run `python3 -m auditlift rank "Your city" --category dentist
   --limit 25` and use the leaderboard in sequence D.

5. **Create a payment link** (5 min)

   Gumroad, Payhip, Lemon Squeezy or a Stripe Payment Link. Put the link in your email
   signature and in the report CTA.

## Keep clients: the $49/month re-audit

Every audit client is a candidate for monitoring. Run their list monthly:

```bash
cp sales/clients.example.csv clients.csv   # edit: url,company,email
python3 -m auditlift monitor clients.csv --out reports/monitor --pages 15 --brand brand.json
```

You get a fresh PDF per client and a ready-to-send progress email showing the score delta,
what was fixed and what is still open. Sell it at **$49/month per client** — it is the
cheapest retention product you can run.

## Files

| File | Use |
|---|---|
| `pricing.md` | Price sheet, packages, upsells, discounts |
| `fiverr-gigs.md` | 3 ready-to-publish marketplace gigs |
| `upwork-proposals.md` | 5 proposal templates |
| `cold-email.md` | 3-step sequences in EN / PL / RU / ES |
| `linkedin-dm.md` | Short DMs for agency owners |
| `reddit-posts.md` | Value-first community posts |
| `objections.md` | 15 objections and answers |
| `contract-sow.md` | Simple statement of work |
| `delivery-checklist.md` | QA before every delivery |
| `gumroad-listing.md` | Digital product listing |
| `lead-sources.md` | Legal places to find prospects |
| `affiliates.md` | Recurring revenue from tools you recommend |
| `clients.example.csv` | Monitoring list template |

## The offer in one sentence

> “I'll audit your website for AI-search visibility, speed, security and conversion, and send
> you a branded report with the exact fixes — $99, delivered within 24 hours.”

## Rules that protect the business

- Never promise rankings, traffic or AI citations. Promise **measurement, fixes and a re-audit**.
- Never send a report you have not opened and sanity-checked.
- Always include your real identity and an opt-out in cold email.
- Do not buy email lists. Use public business data (OSM) and the business's own website.
- Refund immediately if the client says the report missed the point. Reviews matter more than one sale.
