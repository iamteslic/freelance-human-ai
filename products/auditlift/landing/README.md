# Static landing page

`index.html` is a standalone brochure site: hero, audit form, report previews, samples,
pricing, FAQ and legal links. No build step, no framework.

## Publish it for free in 2 minutes

1. Edit `index.html` and replace the AuditLift placeholders (name, email, phone, links) or
   regenerate it from your brand file:

   ```bash
   python3 -m auditlift landing --brand brand.json --out landing/index.html
   ```

2. Drag the whole `landing/` folder into **Netlify Drop** (app.netlify.com/drop) or upload it
   to Cloudflare Pages / any static host.

3. If you host the audit app somewhere, point the form at it:

   ```bash
   python3 -m auditlift landing --endpoint https://audit.example.com/api/audit \
     --brand brand.json --out landing/index.html
   ```

   Without an endpoint, the form opens the visitor's email client (mailto).

## Files

- `index.html` — the page
- `assets/report-p1.png`, `p3`, `p7` — report previews (regenerate from a sample PDF)
- `privacy.html`, `terms.html` — templates; replace the bracketed fields and have them reviewed

## Before publishing

- [ ] Replace every `auditlift.example` / `hello@` placeholder.
- [ ] Confirm prices and the refund policy.
- [ ] Add a real payment/booking link.
- [ ] Replace the sample reports with your own or with permission.
- [ ] Publish a real privacy policy and terms.
- [ ] Test the form on mobile.
