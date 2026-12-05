# TODO — autonomous work queue

Rules: work only inside this directory, never delete unrelated files, never push to GitHub,
stay within 30 GB, keep changes tested, update this file when an item is done.

## Done

- [x] Audit engine: crawler, fetcher, robots, DNS/TLS/SPF/DMARC
- [x] 104 checks across 7 categories with weights and benchmarks
- [x] White-label HTML report (interactive, print-ready)
- [x] PDF pipeline (flat ODF → LibreOffice, cover/body merge)
- [x] Fix pack: robots.txt, llms.txt, schema, meta, headers, badge embed
- [x] Embeddable AI-readiness badge (SVG + PNG)
- [x] Lead finder (OpenStreetMap) + website enrichment + bulk audit
- [x] Local web app: landing, live audit, queue, rate limit, SSRF guard
- [x] CLI: audit, batch, leads, serve, init, landing, badge, compare
- [x] Test suite (9 tests, fixture server, PDF smoke test)
- [x] Business plan, pricing, sales kit (Fiverr, Upwork, email, DMs, objections, SOW)
- [x] Docker, systemd, nginx, cloudflared tunnel script
- [x] Three public sample reports

## Next (highest value first)

- [x] Finish `RESEARCH.md` from the 20-site local audit (original data for marketing)
- [x] Regenerate the three samples with badge + subnav + latest report styles
- [x] Add a re-audit / score-history section to the HTML report (before/after table)
- [x] Persist web-app jobs to disk so report links survive a restart
- [x] Add `--competitors url1,url2` to the Deep tier (side-by-side scorecard)
- [x] Add PDF metadata (title, author, subject) in the document properties
- [x] One-page `quick` audit for cold outreach
- [x] SSRF protection for redirects and discovered links
- [ ] Add 5 more checks: hreflang, mobile tap targets, canonical conflicts, duplicate meta, structured-data required fields
      — deferred: the current 104 checks are validated; adding low-signal checks risks noise and a
      marketing-count rewrite. Revisit after the first 20 paid audits.
- [x] Add webui + leads + badge tests
- [x] Test the `quick` + `leads --quick` flow end-to-end
- [x] Add `rank` command: local AI-readiness leaderboard for a city/category
- [x] Create 3 marketplace gig images from sample pages (1280×769 crops)
- [x] Write 3 long-form articles from the research data (`content/`)
- [x] Write 10 short LinkedIn/Reddit posts from the research data (`content/social-posts.md`)
- [x] Add a public “free checker” mode with a watermark (email capture pending)
- [ ] Localise the landing page into PL/RU/ES — deferred until a market is chosen
- [ ] Add a simple CRM (SQLite) for leads → audits → invoices — CSV + monitor summary is enough for now
- [x] Add an order form + Stripe/Gumroad link placeholders
- [x] Package a zip release for Gumroad (`make release`)
- [x] Add `docs/` with a 60-second demo script, methodology, API, validation and competitive notes
- [x] Test the whole flow on a clean copy of the folder
- [x] Review every check for false positives against real sites (`docs/validation.md`)
- [x] Add a “what changed” diff to the re-audit report and email drafts
- [x] Add `monitor` command + weekly monitoring script/docs
- [x] Set up a weekly monitoring script for active clients (`deploy/weekly-monitor.sh`)

## Ideas / later

- [ ] Hosted SaaS with accounts and scheduled audits
- [ ] White-label reseller portal
- [ ] Industry benchmark reports (dental, legal, home services)
- [ ] Chrome extension: “audit this page”
- [ ] Slack bot: `/audit domain`
- [ ] Public leaderboard of AI-ready local businesses (with consent)
- [ ] WordPress plugin that serves llms.txt and schema
- [ ] AI-generated fix suggestions per finding (requires a model API, optional)
- [ ] Compare against competitors’ public pricing pages (manual research)

## Known limitations

- No headless browser: JavaScript-rendered content may be undercounted.
- Core Web Vitals are estimated from server/asset metrics, not field data.
- OSM lead coverage varies by city; enrichment only reads public homepages.
- PDF requires LibreOffice; the HTML report is the fallback.
- Web app jobs are in memory (report links break after restart) — fix pending.
