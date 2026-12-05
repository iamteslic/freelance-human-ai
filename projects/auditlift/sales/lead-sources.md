# Where to find prospects (legally, for free)

The built-in lead finder is the fastest source. The rest are supplements.

## 1. OpenStreetMap + built-in finder (primary)

```bash
python3 -m auditlift leads "Demo City, Poland" --category dentist --limit 80 --enrich 40
python3 -m auditlift leads "Austin, TX" --category plumber --limit 80 --enrich 40
python3 -m auditlift leads "Berlin, Germany" --category restaurant --limit 80 --enrich 40
```

Why it works: OSM returns small, local, owner-operated businesses with a website and often a
phone/email. ODbL licence requires attribution — keep the CSV header note if you redistribute.

Good categories for audits (high ticket, weak sites): dentist, doctor, lawyer, accountant,
architect, plumber, electrician, builder, real_estate, car_repair, hotel, veterinary,
cosmetic/beauty, private schools.

## 2. Search-engine “site:” queries (manual research)

Use a browser and look for businesses with weak sites. Examples:

- `site:.pl "stomatolog" "Demo City"` (or your city + category)
- `"dentist in [city]" -site:facebook.com -site:yelp.com`
- `intitle:"index of" ...` — no, don't; that's for finding exposed files, not prospects.

Look for: no meta description in the snippet, `http://` URLs, `?page_id=` URLs, “Website
coming soon”, Wix/Tilda free subdomains, Facebook pages instead of a site.

## 3. Google Maps / Apple Maps (manual)

Search a category + city, open the website link for each listing, note the ones that are
slow, insecure or dated. Copy the business name and site manually. **Do not scrape** Maps;
use it as a research tool and respect its terms.

## 4. Industry directories and associations

- Dental/medical chambers, bar associations, contractor associations
- Chamber of commerce member lists (often public PDFs)
- Local “best of” awards pages
- Franchise directories (multi-location = bigger budgets)

These are usually public lists of businesses; verify each site and contact the business, not
individuals.

## 5. New-business signals

- Local newspaper “new business openings” columns
- New LLC registrations (public registries in many countries)
- “Now open” posts in local Facebook groups
- New locations announced on LinkedIn

New businesses need a site and have budget; they are receptive to a free audit.

## 6. Marketplace buyers

- Fiverr/Upwork buyers who post “audit my website”, “SEO audit”, “why is my site slow”
- Freelancer communities where agency owners ask for white-label help
- `r/SEO`, `r/bigseo`, `r/webdev`, `r/smallbusiness` — answer questions, don't spam

## 7. Referrals and existing clients

Ask every happy client: “Do you know one other business owner who'd find this useful?”
A warm intro converts 5–10× better than cold email. Offer a $25 credit or a free re-audit.

## 8. Agencies (highest leverage)

Find agencies via:

- Clutch, DesignRush, GoodFirms (manual research; do not scrape)
- Local web-design meetups and Slack/Discord communities
- “Made by [agency]” footers on local business sites
- LinkedIn search: “founder” + “web design agency” + city

Pitch the white-label licence, not a one-off audit.

## Qualification checklist

Before spending time, check:

- [ ] The business is real and active (recent reviews/posts).
- [ ] The website is theirs (not a Facebook page or a marketplace listing).
- [ ] There is an obvious gap (no HTTPS, no H1, slow, JS-only, no privacy policy).
- [ ] They sell something with meaningful margin (clinic, lawyer, contractor, hotel).
- [ ] You can find a business email or contact form.
- [ ] You are not contacting a direct competitor of an existing client in a way that
      breaches confidentiality.

## Contact-data hygiene

- Prefer role addresses (`info@`, `office@`, `contact@`).
- Verify the domain matches the business (avoid Gmail addresses unless it's the only contact).
- Keep a suppression list of opt-outs and never contact them again.
- Delete prospect data you no longer need (GDPR data-minimisation).
- Do not buy scraped email lists; deliverability and legal risk are not worth it.

## Volume plan

| Week | New prospects | Free audits | Paid conversions (target) |
|---|---|---|---|
| 1 | 100 | 15 | 2 |
| 2 | 150 | 25 | 4 |
| 3 | 200 | 30 | 6 |
| 4 | 250 | 40 | 8 |

At 20–30% free-to-paid conversion, 40 free audits produce 8–12 sales.
