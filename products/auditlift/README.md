# AuditLift

**White-label website health & AI-readiness audits — built to be sold tomorrow.**

> New here? Read **`START-HERE.md`** first. It is a 10-minute orientation with the exact
> commands to produce a sellable report and find the first prospects.

AuditLift crawls a real website, runs **104 checks across 7 dimensions**, and produces a
client-ready **HTML + PDF report** with evidence, business impact, a 90-day roadmap and a
**copy-paste fix pack** (robots.txt, llms.txt, schema, meta tags, security headers).

It also includes a **local business lead finder** (OpenStreetMap), a **web app** for live
demo audits, and a complete **sales kit** so the first paid audit can happen today.

```
┌──────────────────────────────────────────────────────────────────┐
│  auditlift audit client.com --company "Client Name"              │
│  → reports/client.com-.../report.pdf                             │
└──────────────────────────────────────────────────────────────────┘
```

---

## Why this sells

Businesses are terrified of two things in 2026:

1. **Being invisible in AI answers** (ChatGPT, Claude, Perplexity, Google AI Overviews).
2. **Losing money to a slow, insecure, non-compliant website.**

Most agencies cannot explain either in concrete terms. AuditLift turns both into a
scored, evidence-based document with fixes a developer can apply the same day.

The AI-readiness half is the wedge: it is new, urgent, poorly served, and almost every
small business scores badly on it. The other six dimensions make the report feel
comprehensive and justify a higher price.

---

## Quick start

Requirements: Python 3.10+, `requests`, `beautifulsoup4`, `lxml`, `matplotlib`, and
LibreOffice (`soffice`) for PDF. All are already installed on this machine.

```bash
cd /home/iamteslic/Загрузки/bussines_idea_plan_solution/projects/auditlift

# 1. Audit one site
python3 -m auditlift audit https://example.com --company "Example Inc" --pages 15

# 2. Open the report
xdg-open reports/example.com-*/report.html

# 3. Find 80 local businesses with emails, then audit the first 10
python3 -m auditlift leads "Krakow, Poland" --category dentist --limit 80 --enrich 30 --audit 10
```

Every audit creates:

```
reports/<domain>-<timestamp>/
├── report.html      # interactive, self-contained, print-ready
├── report.pdf       # branded PDF (LibreOffice)
├── report.json      # machine-readable results
├── fixes/           # robots.txt, llms.txt, schema, headers, meta tags
├── score-gauge.png
├── category-bars.png
└── priority-matrix.png
```

---

## Five ways to make money with it

| # | Offer | Price | Time to deliver | Who buys |
|---|-------|-------|-----------------|----------|
| 1 | **Starter audit** (1 site, ≤10 pages) | **$49** | 15 min | Local businesses, solo founders |
| 2 | **Pro audit** (≤25 pages + fix pack + 30-min call) | **$99** | 45 min | SMBs, clinics, agencies' clients |
| 3 | **Agency white-label** (unlimited reports) | **$299/mo** | recurring | Web agencies, SEO freelancers |
| 4 | **Implementation** of the fixes | **$500–2,500** | 1–3 days | Clients who don't have a developer |
| 5 | **Lead-gen reports** for agencies | **$5–15/report** bulk | automated | Agencies prospecting locally |

Gross margin is effectively **100%**: the only cost is the machine you already pay for.

See **`BUSINESS_PLAN.md`** for market sizing, unit economics and a 30-day plan.
See **`docs/validation.md`** for what was tested and known limitations.
See **`sales/`** for listing copy, cold emails, DMs, proposals, contracts and objections.

---

## The product

### 7 dimensions, 104 checks

| Category | Weight | Examples |
|----------|--------|----------|
| Search foundations | 22% | titles, meta, H1, canonicals, sitemap, robots, internal links, schema, broken links, 404s |
| **AI search readiness** | **20%** | llms.txt, GPTBot / ClaudeBot / PerplexityBot access, Organization entity, FAQ schema, answer-first blocks, JS dependency, freshness |
| Speed & delivery | 14% | measured warm TTFB, HTML weight, CSS/JS bytes, blocking resources, cache headers, image formats, third-party hosts, HTTP/2 |
| Security & trust | 16% | HTTPS, HSTS, CSP, TLS expiry, SPF, DMARC, exposed `.env`/`.git`, cookies, leaked keys |
| Accessibility | 9% | labels, heading order, landmarks, focus traps, zoom, iframes, table headers |
| Content & conversion | 12% | value proposition, CTAs, proof, pricing, readability, specificity |
| Privacy & compliance | 7% | privacy policy, cookie consent, tracker gating, terms, accessibility statement |

Each failing check contains:

- **Evidence** measured from the live site
- **Why it matters** in commercial terms
- **What to do**, with impact/effort ratings
- **A copy-paste snippet** where possible

### The fix pack

`fixes/` contains deployable files generated from the findings:

- `robots.txt` with AI-crawler permissions and sitemap
- `llms.txt` built from the crawled pages
- `schema-organization.json` and `schema-faq.json`
- `meta-tags.html`
- `nginx-security.conf`, `htaccess-security.txt`, `netlify-_headers.txt`, `vercel.json`
- `answer-first-block.html`
- `README-FIXES.md` with deployment order

This is what turns an audit into a paid deliverable instead of a PDF nobody acts on.

---

## Commands

```bash
python3 -m auditlift audit URL [--pages 20] [--company NAME] [--competitors URL1,URL2] [--no-pdf]
python3 -m auditlift quick URL [--pages 5]          # one-page PDF for cold outreach
python3 -m auditlift doctor                         # environment check
python3 -m auditlift batch sites.csv [--limit 50]
python3 -m auditlift leads "City, Country" --category dentist --limit 80 --enrich 30 --audit 10
python3 -m auditlift leads "City, Country" --category dentist --limit 20 --quick 5   # 1-page PDFs + email drafts
python3 -m auditlift rank "City, Country" --category dentist --limit 25   # local leaderboard
python3 -m auditlift monitor clients.csv --out reports/monitor   # recurring re-audits + drafts
python3 -m auditlift serve --port 8080            # landing page + live audit app
python3 -m auditlift landing --out landing/index.html
python3 -m auditlift init --dir .                # brand.json + config.json
python3 -m auditlift compare before.json after.json
```

`--category` options: dentist, doctor, veterinary, restaurant, cafe, bakery, bar, hotel,
plumber, electrician, builder, hairdresser, gym, lawyer, accountant, real_estate,
car_repair, car_dealer, photographer, florist, cleaning, it, marketing, architect,
travel, furniture, clothing, school, kindergarten, or `key=value` for a custom OSM tag.

---

## White-label it in 2 minutes

```bash
python3 -m auditlift init
# edit brand.json: name, colour, email, phone, CTA
python3 -m auditlift audit client.com --brand brand.json --company "Client Ltd"
```

`brand.json` controls the report cover, colours, CTA page and the landing page.
Set `show_powered_by: false` for a fully unbranded agency report.

Example:

```json
{
  "name": "Northline Studio",
  "tagline": "Websites that get found",
  "color": "#0E7C66",
  "ink": "#0B1B33",
  "email": "hello@northline.studio",
  "phone": "+44 20 0000 0000",
  "website": "https://northline.studio",
  "cta_title": "Want us to implement this?",
  "cta_text": "Book a 15-minute call and we'll fix the top five items this week.",
  "show_powered_by": false
}
```

---

## Live demo app

```bash
python3 -m auditlift serve --port 8080
# http://127.0.0.1:8080
```

The app includes a landing page, a live audit form, a job queue, rate limiting,
SSRF protection (private IPs are rejected) and private report links.

To expose it publicly for free without an account:

```bash
bash deploy/tunnel.sh     # downloads cloudflared into ./bin and prints a public URL
```

---

## Deployment

- **Docker**: `docker build -t auditlift . && docker run -p 8080:8080 auditlift`
- **systemd**: `deploy/auditlift.service`
- **nginx**: `deploy/nginx.conf`
- **free hosts**: see `deploy/README.md` (Fly.io, Render, Railway, a VPS, or a home tunnel)
- **static landing only**: `landing/index.html` — drag into Netlify Drop; see `landing/README.md`

The Docker image installs LibreOffice for PDF generation. Without it, HTML reports still work.

---

## Legal and ethical guardrails

- The crawler identifies itself, respects `robots.txt`, rate-limits per host and reads only public pages.
- No authentication is bypassed, no private data is accessed, no vulnerability is exploited.
- The security probes are read-only requests to common public paths (`.env`, `.git/config`, backups).
  They do **not** attempt logins, injection or exploitation.
- Cold outreach must follow the law in your market: include your identity and address, honour opt-outs,
  and email business addresses about relevant business matters. The kit includes compliant templates.
- Reports are professional diagnostics, not legal advice. Say so in the report (already included).

---

## Architecture

```
auditlift/
├── net.py          # polite fetcher, robots, DNS, TLS, SPF/DMARC
├── crawl.py        # bounded crawler, sitemaps, well-known probes
├── extract.py      # HTML → structured Page (schema, links, trackers, tech)
├── analyze/        # 104 checks in 7 modules
├── score.py        # weighting, benchmarks, narrative, roadmap
├── fixes.py        # deployable fix pack
├── report/
│   ├── html.py     # self-contained interactive report
│   ├── fodt.py     # flat-ODF builder (full layout control)
│   └── pdf.py      # LibreOffice → PDF, cover/body merge
├── leads.py        # OpenStreetMap lead finder + enrichment
├── webui.py        # landing page, API, job queue
└── cli.py
```

No external API keys. No paid services. No telemetry. Everything runs locally.

---

## Tests

```bash
python3 -m pytest tests -q      # or: python3 tests/run_tests.py
```

The suite covers scoring math, robots parsing, HTML extraction, fix pack generation
and end-to-end report rendering against a local fixture server.

---

## Roadmap (next 10 hours of autonomous work)

- [x] Engine, 104 checks, scoring, benchmarks
- [x] HTML + PDF reports, white-label, fix pack
- [x] Lead finder with email enrichment
- [x] Live web app with SSRF protection
- [x] 3 polished public sample reports
- [x] Automated test suite
- [ ] Landing page screenshots and deployment assets
- [ ] Competitor comparison page
- [ ] Second product: embeddable AI-readiness badge
- [ ] Polish PDF cover and typography

Built with Python standard library, `requests`, `BeautifulSoup`, `matplotlib` and LibreOffice.
