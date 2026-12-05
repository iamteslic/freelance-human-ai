# Business plan — AuditLift

**A zero-capital, high-margin website audit business that can take its first payment tomorrow.**

Last updated: 5 December 2026 · Owner: the operator of this machine · Status: product built, ready to sell

---

## 1. Executive summary

AuditLift is a **productized service and white-label tool** that audits a website across
seven commercial dimensions and delivers a branded PDF with prioritised fixes.

The wedge is **AI search readiness**. In 2025–2026 businesses discovered that being
invisible to ChatGPT, Claude, Perplexity and Google AI Overviews directly costs them
customers — but almost no local agency can measure or fix it. AuditLift measures it with
concrete checks (llms.txt, crawler permissions, entity schema, answer-first content,
JavaScript dependency) and combines it with six familiar dimensions (SEO, speed,
security, accessibility, content, privacy) so the report justifies a premium.

**Why this can start immediately**

- No inventory, no ad spend, no hosting required to deliver the first report.
- The machine already has every dependency.
- Delivery is 15–45 minutes per report; gross margin is ~100%.
- The lead finder produces a targeted prospect list with emails from open data (ODbL).
- Three distribution paths are free: marketplaces (Fiverr/Upwork), cold outreach with
  free mini-audits, and agency white-label partnerships.

**Target in 30 days:** 10–20 paid audits ($49–99) and 1–3 agency retainers ($299/mo),
i.e. **$800–2,500** in month one with zero cash outlay.

---

## 2. The problem and why now

### 2.1 The shift to answer engines

Buyers increasingly ask an assistant instead of scrolling ten blue links. Assistants answer
from a small set of machine-readable, well-structured sources. A business that is not
crawlable, not structured, and not quotable simply does not exist in that channel.

Most SMB sites fail at least four of these:

1. `robots.txt` blocks or says nothing about AI crawlers.
2. No `llms.txt`, no Organization schema, no `sameAs` profiles.
3. Content is client-rendered, so crawlers see an empty page.
4. No FAQ answers written as extractable passages.
5. No dates, authors or sources, so answers cannot be trusted.

### 2.2 The trust gap

Agency proposals say “we'll improve your SEO”. They rarely show a measured baseline.
An audit with evidence, a score, a benchmark and a fix pack shortens the sales cycle
because the prospect can verify every claim.

### 2.3 The cost gap

Funded AI-visibility platforms target mid-market and enterprise: typical plans run from
roughly **$99 to $500+ per month**, often annual, often with onboarding. Local businesses
and small agencies will not pay that to test a new channel. A **$49–99 one-off audit**
and a **$299/mo white-label licence** sit in the gap.

---

## 3. Product

### 3.1 What the customer receives

| Artifact | Purpose |
|---|---|
| Branded PDF (20–30 pages) | The deliverable they forward internally |
| Interactive HTML report | Shareable link, filterable findings |
| Score + 7 category scores vs benchmark | Instant diagnosis |
| Prioritised findings with evidence | Credibility |
| Impact/effort matrix and 30/60/90 roadmap | Tells them what to do first |
| Copy-paste fix pack | Makes implementation trivial |
| JSON export | For agencies and technical teams |

### 3.2 Why it is hard to copy

- **Breadth + depth in one pass**: 104 checks, measured not guessed (warm TTFB, asset
  bytes, TLS, DNS, DMARC, exposed files, tracker gating).
- **Fix pack generation**: competitors stop at recommendations; AuditLift ships the files.
- **Lead finder + audit in one CLI**: a full prospecting-to-delivery pipeline.
- **Local-first**: no per-report API cost, no data leaving the machine, works offline
  after the crawl.
- **White-label by config**: an agency can resell it as its own product in minutes.

### 3.3 Product ladder

| Tier | Price | Scope | Margin |
|---|---|---|---|
| Free mini-audit | $0 | 1 page, top 5 findings, watermark | Lead magnet |
| Starter | $49 | ≤10 pages, HTML+PDF | ~100% |
| Pro | $99 | ≤25 pages, fix pack, 30-min call | ~99% |
| Deep | $199 | ≤60 pages + 2 competitors + roadmap workshop | ~99% |
| Agency | $299/mo | Unlimited white-label reports, batch, lead finder | ~100% |
| Implementation | $500–2,500 | Apply the fixes, re-audit, report | 85–95% |
| Monitoring | $49/mo | Monthly re-audit + progress email | ~100% |

**Pricing logic:** $49 is an impulse purchase for a business owner and a trivial expense
for an agency. $99 is the default because it includes the fix pack and a call. $299/mo is
priced below one hour of a senior consultant and replaces a $50–200/mo tool subscription.

---

## 4. Market

### 4.1 Sizing (estimates, to be validated)

- ~200M+ active websites globally; ~40–60M small businesses with a website.
- Web design/SEO agencies worldwide: hundreds of thousands; a single agency needs 5–50
  prospect audits per month.
- AI-visibility software is a fast-growing category with funded entrants, but penetration
  among SMBs is still low.

Even a **0.0001%** share of the SMB market is thousands of audits. The constraint is
distribution, not market size.

### 4.2 Ideal customer profiles

| ICP | Pain | Trigger | Willingness to pay |
|---|---|---|---|
| **Local SMB** (clinic, lawyer, dentist, contractor, hotel) | invisible on Google/AI, site feels dated | new competitor, lost leads, new website quote | $49–199 one-off |
| **Web agency / freelancer** | needs fast, credible audits to win clients | pitching, onboarding, quarterly reviews | $99–299/mo |
| **SEO consultant** | AI-visibility is a new upsell | client asks “why don't we show in ChatGPT?” | $99–299/mo |
| **Franchise / multi-location** | inconsistent sites across locations | expansion, brand audit | $500–2,500 project |

### 4.3 Competition

| Player | Focus | Price (public, approximate) | Gap AuditLift fills |
|---|---|---|---|
| Profound, Athena, Peec, Scrunch | AI visibility monitoring | $99–500+/mo | Requires subscription, English-first, no local lead gen, no fix pack |
| Otterly, Rankscale | AI visibility tracking | $29–199/mo | Tracking, not remediation |
| Semrush/Ahrefs | SEO suites | $100–500/mo | No AI-answer readiness, no client-ready audit narrative |
| Local agencies | services | $500–3,000/project | Slow, inconsistent, expensive |

**Positioning:** “The $99 audit that shows a local business why AI ignores it — and gives
their developer the exact files to fix it.” Not a monitoring platform; a **sales and
diagnosis instrument**.

---

## 4.4 Original field data

We audited dental practices in Demo City found through OpenStreetMap (one page per site, same
thresholds as paid reports); 25 were analysed. Full data: `RESEARCH.md`.

| Finding | Share of sites |
|---|---|
| Average overall score | **63/100** |
| Average AI-search readiness | **37/100** |
| No `llms.txt` at all | 88% |
| No complete Organization entity | 84% |
| No question-and-answer content | 76% |
| No JSON-LD on the homepage | 68% |
| Missing/weak meta description | 72% |
| No single H1 | 60% |
| JS-dependent content | 44% |

This is a small convenience sample, but it matches what the product sees everywhere: local
businesses have functional websites and almost no machine-readable facts. That gap is the
sales message.

## 5. Unit economics

### 5.1 Cost per report

| Item | Cost |
|---|---|
| Compute (machine already owned) | $0 marginal |
| LibreOffice, Python, OSM data | $0 |
| Payment processing (Gumroad/Stripe ~5–10%) | $2.50–10 on a $49–99 sale |
| Your time (15–45 min) | opportunity cost |
| **Cash cost** | **≈ $0–10** |

### 5.2 Margin

At $99 with a 7% processor fee: **$92 gross profit**, >90% margin before time.
At 10 reports/week: **~$920/week** for ~8 hours of work.

### 5.3 Capacity

One audit of 20 pages takes ~60–120 seconds of crawler time plus ~5–10 s of PDF rendering.
Four audits can run in parallel on 16 cores / 15 GB RAM with no issue. Practical capacity:
**100+ reports/day**, far above expected demand in month one.

Disk: each report is ~1–2 MB (PDF + PNG + HTML). 1,000 reports ≈ 1.5 GB, inside the 30 GB budget.

---

## 6. Go-to-market

### 6.1 Channel ranking (effort vs. speed)

| Channel | Cash cost | Time to first sale | Expected yield | Priority |
|---|---|---|---|---|
| **Fiverr / Upwork gigs** | $0 | 1–7 days | 1–5 sales/month | 1 |
| **Direct outreach with a free audit** | $0 | 1–3 days | 2–8% of contacted | 2 |
| **Agency white-label partnerships** | $0 | 3–14 days | 1 retainer per 20–30 contacts | 3 |
| **Local business groups / communities** | $0 | 3–14 days | low but warm | 4 |
| **Gumroad digital product** | $0 | 1–14 days | passive, low volume | 5 |
| **SEO/content site** | $0 | 30–90 days | compounding | 6 |
| **Paid ads** | $ required | — | excluded (no capital) | — |

### 6.2 The outreach engine

1. `auditlift leads "City" --category dentist --enrich 40`
2. Pick 20 sites with obvious issues (no H1, no meta description, no HTTPS, JS-only).
3. Run audits (batch, no PDF for speed; generate PDF for the best 5).
4. Send a 90-word email with **three specific findings** and the free report attached/linked.
5. Offer: “I can fix these for $X, or send you the developer-ready pack for $99.”

The lead finder uses OpenStreetMap (ODbL) and extracts public business emails from the
business's own website. This is business-to-business contact data, not purchased personal data.

### 6.3 Marketplace listings

Three gigs, all free to publish:

- “I will audit your website for AI search visibility (ChatGPT, Perplexity, Google AI)”
- “I will fix your website's technical SEO, speed and security issues”
- “I will create a white-label website audit report for your agency”

Price the first at $49, add 24-hour delivery and one revision. Over-deliver: include the
fix pack on the first order to earn the review.

### 6.4 Agency partnership script

> “You already sell SEO. I built a white-label audit that shows clients why AI assistants
> ignore them, with the exact schema/llms.txt/security files to fix it. You put your logo on
> it. I'll run your first three prospect audits free — if they help you close, we can do
> unlimited reports for $299/mo.”

Agencies buy distribution and credibility; the price is below their hourly rate.

### 6.5 Funnel math (conservative)

Assume 300 cold emails in month one:

- 35% open = 105
- 6% reply = 18
- 50% of repliers accept a free audit = 9
- 30% of free audits convert to paid = **~3 sales × $99 = $297**
- 1–2 agency conversations → **$299/mo**

With better targeting and a portfolio of samples, 2–3× is realistic.

---

## 7. 30-day launch plan

### Day 1 (today)

- [x] Build the product (engine, reports, fix pack, lead finder, web app)
- [ ] Generate 3 sample reports (one strong site, two weak local sites)
- [ ] Set brand.json with real contact details
- [ ] Publish 3 Fiverr/Upwork gigs using `sales/fiverr-gigs.md`
- [ ] Create a Gumroad/Payhip product using `sales/gumroad-listing.md`
- [ ] Send 20 free mini-audits to local businesses

### Day 2–3

- [ ] Follow up with everyone who opened but didn't reply
- [ ] Post one teardown (anonymised) in 2 communities where promotion is allowed
- [ ] Contact 20 agencies with the white-label offer
- [ ] Add a payment link and a one-page order form

### Day 4–7

- [ ] Deliver first paid audits; ask for a testimonial and a referral
- [ ] Turn the best report into a public case study
- [ ] Raise Pro to $99 and add a $199 deep tier
- [ ] Build a list of 200 prospects in 3 cities/categories

### Week 2

- [ ] 100 cold emails, 5 free audits/day
- [ ] Publish the public demo (tunnel or hosted)
- [ ] Pitch 3 local business associations / chambers
- [ ] Launch the affiliate section in reports

### Week 3

- [ ] Convert 1–2 agencies to $299/mo
- [ ] Add competitor benchmarking to the Deep tier
- [ ] Create a “re-audit after fixes” upsell
- [ ] Ask every buyer for a Google/Fiverr review

### Week 4

- [ ] Review conversion by channel; double down on the best
- [ ] Package the top 3 objections into sales copy
- [ ] Raise prices if demand exceeds capacity
- [ ] Decide: stay productized service or build the SaaS

---

## 8. Sales assets

All copy is in `sales/`:

- `fiverr-gigs.md` — 3 ready listings
- `upwork-proposals.md` — 5 proposals
- `cold-email.md` — sequences in EN/PL/RU/ES
- `linkedin-dm.md` — short DMs for agency owners
- `reddit-posts.md` — value-first posts
- `objections.md` — 15 objections and answers
- `contract-sow.md` — simple statement of work
- `delivery-checklist.md` — QA before sending
- `pricing.md` — price sheet and upsells
- `gumroad-listing.md` — digital product copy
- `lead-sources.md` — where to find prospects legally
- `affiliates.md` — recurring revenue from recommended tools

---

## 9. Delivery SOP

1. Run the audit with `--pages 15` (Starter) or `--pages 30` (Pro).
2. Open the HTML report and read every failure. Remove anything that is clearly a false
   positive (rare) by judging the evidence.
3. Add a 3-sentence personal note at the top of the email, referencing one specific thing
   you saw on their site.
4. Check the fix pack TODOs; personalise the company name, phone and city.
5. Send the PDF, the HTML link, and a 3-bullet summary.
6. Offer two next steps: implement themselves (fix pack) or book a call.
7. Schedule a re-audit in 30 days (free with Pro) — this is the retention hook.

**Quality rule:** never send a report you have not opened yourself. One wrong “critical”
finding destroys trust faster than ten correct ones build it.

---

## 10. Legal, ethical, and platform rules

- **Crawling:** respect robots.txt, identify the bot, rate-limit, read public pages only.
- **Security checks:** read-only requests to public paths; no exploitation, no auth bypass.
- **Outreach:** B2B only, relevant, truthful; include identity, address and an opt-out;
  honour opt-outs immediately; follow GDPR legitimate-interest rules and CAN-SPAM.
  Do not email personal addresses scraped from social media.
- **OpenStreetMap:** data © OpenStreetMap contributors, ODbL 1.0. Attribution is included
  in the lead CSV/JSON metadata; keep it if you redistribute the data.
- **Reports:** state that they are diagnostic opinions, not legal advice (already in the PDF).
- **Guarantees:** never promise rankings or AI citations; promise measurement, fixes and a re-audit.
- **Client data:** reports contain public information only; store them securely and delete on request.

---

## 11. Risks and mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Cold email marked as spam | Medium | High | Small volumes, personalisation, warm domain, plain text, opt-out, no attachments on first touch |
| Fiverr/Upwork account restrictions | Low | Medium | Follow ToS, no external payment links in messages |
| False-positive findings | Medium | High | Human review, conservative thresholds, evidence shown |
| Competitors copy the format | High | Low | Speed, local lead engine, white-label relationships |
| Site blocks the crawler | Medium | Low | Report the limitation honestly; offer a manual review tier |
| AI-search hype fades | Low | Medium | Six other dimensions already have standalone value |
| Payment chargebacks | Low | Low | Clear scope, deliverables, written approval |
| Machine overload | Low | Low | Concurrency caps, per-job limits, queue |

---

## 12. KPIs and decision gates

Track weekly:

- Audits delivered / week
- Free → paid conversion
- Average order value
- Reply rate by channel
- Agency conversations → retainers
- Delivery time per report
- Refund rate

**Decision gates**

- Week 2: ≥3 paid audits or ≥1 agency trial → continue.
- Week 4: ≥$500 revenue or ≥2 retainers → raise prices and scale outreach.
- Week 8: <$300 revenue with >300 outreach touches → change ICP or positioning
  (e.g., pivot to agency-only white-label).

---

## 13. Scaling paths

1. **Agency-first SaaS** ($299–999/mo): hosted dashboard, scheduled re-audits, client seats.
2. **White-label reseller programme**: agencies resell at $99–199; you keep $49–99/report.
3. **Data products**: anonymised AI-readiness benchmarks by industry/city (PR and lead gen).
4. **Implementation arm**: charge $500–2,500 to apply the fix pack; highest revenue per client.
5. **Affiliate revenue**: recommend hosting, security and SEO tools inside reports.
6. **Courses/templates**: “Sell AI audits” kit for freelancers ($79–199).

The product is deliberately modular: the same engine powers a service, a SaaS, a
marketplace gig and a white-label licence.

---

## 14. Financial scenarios (monthly, conservative)

| Line | Month 1 | Month 3 | Month 6 |
|---|---|---|---|
| Starter audits ($49) | 5 | 10 | 15 |
| Pro audits ($99) | 6 | 15 | 25 |
| Deep audits ($199) | 0 | 3 | 6 |
| Agency retainers ($299) | 1 | 3 | 6 |
| Implementation ($750 avg) | 0 | 1 | 2 |
| **Revenue** | **~$1,042** | **~$3,334** | **~$6,219** |
| Cash costs | ~$50 | ~$120 | ~$250 |
| **Gross profit** | **~$992** | **~$3,214** | **~$5,969** |

Assumptions: no paid ads, 2–4 hours/day, outreach converting at the conservative rates in
§6.5. These are targets, not guarantees.

---

## 15. The one-page answer

> AuditLift sells a **$99 AI-readiness and website health audit** to local businesses and
> a **$299/mo white-label licence** to agencies. It runs locally, costs nothing per report,
> and ships a PDF plus the actual fix files. The first customers come from free audits of
> businesses found through OpenStreetMap and from three marketplace gigs. The goal is
> $1,000 in month one and $3,000+/month by month three, with no capital at risk.
