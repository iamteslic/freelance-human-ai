# Delivery checklist

Run this before sending **every** report. Ten minutes of QA protects the price and the review.

## 1. Generate

```bash
python3 -m auditlift audit https://CLIENT.com \
  --pages 15 \
  --company "Client Name" \
  --brand brand.json \
  --out reports
```

For Pro/Deep, use `--pages 30` or `--thorough`.

## 2. Sanity-check the crawl

- [ ] Correct domain and final URL (www vs non-www, https).
- [ ] Page count is plausible (not 1 page because of a bot wall).
- [ ] No `blocked-by-robots` or HTTP 403 warning you haven't explained.
- [ ] The homepage is the real page, not a cookie wall or “enable JavaScript” screen.
- [ ] `tech` list matches reality (WordPress, Shopify, etc.).

## 3. Review every failure

Open the HTML report and read each `fail`:

- [ ] Is the evidence real? (Check the live page if unsure.)
- [ ] Is the recommendation appropriate for this business model?
- [ ] Remove or soften anything that is technically true but commercially irrelevant.
- [ ] No contradictory findings (e.g., “no H1” and “H1 is too long”).

If a check is wrong, fix the data before sending — do not explain it away in the email.

## 4. Personalise the fix pack

- [ ] `fixes/llms.txt`: company name, offer, city, contact details.
- [ ] `fixes/schema-organization.json`: legal name, address, phone, `sameAs` profiles.
- [ ] `fixes/meta-tags.html`: real title and description (not the generic fallback).
- [ ] `fixes/README-FIXES.md`: client name and deployment order.
- [ ] Replace every `TODO`.

## 5. Check the PDF

- [ ] Cover shows the right client name and domain.
- [ ] Score and grade match the HTML.
- [ ] Charts render (no missing images).
- [ ] No blank pages or cut-off tables.
- [ ] Page numbers start at 1 on the first body page.
- [ ] Contact details on the CTA page are yours and correct.
- [ ] `pdftotext report.pdf - | head` reads cleanly (no encoding issues).

## 6. Write the email

Subject: `[Client] — your website audit`

> Hi [Name],
>
> Attached is the audit for [domain] ([score]/100). The three things I'd fix first:
>
> 1. [Finding + one-line impact]
> 2. [Finding + one-line impact]
> 3. [Finding + one-line impact]
>
> Pages [x]–[y] explain each one; the `fixes/` folder has the files your developer can drop in.
>
> If you'd like me to handle the implementation, reply with a good time for a 15-minute call.
>
> [Your name]
> [Company] · [phone]

## 7. Send

- [ ] PDF attached (under 10 MB) or a private link.
- [ ] HTML report link (optional, self-contained file also works).
- [ ] Fix pack as a zip.
- [ ] Mention the free re-audit window.
- [ ] Log the client in a simple CRM (name, date, score, next follow-up).

## 8. Follow up

- Day 2: “Did you get a chance to look?”
- Day 7: “Should I close your file?”
- Day 30: re-audit reminder if fixes were deployed.

## Red flags to stop and re-run

- Homepage status not 200.
- Only one page crawled on a multi-page site.
- Report says “no HTTPS” but the browser shows a padlock.
- Score differs wildly between two runs (site changed or crawl was blocked).
- PDF text is garbled (font/encoding issue) — regenerate before sending.

## Files to keep

Keep `report.json` for comparisons (`auditlift compare before.json after.json`) and the
`fixes/` folder for the implementation upsell. Archive everything for 12 months.
