# Competitive landscape (working notes)

The market has three layers. AuditLift sits between them deliberately.

## 1. AI-visibility platforms

Tools that track how brands appear in ChatGPT, Perplexity, Gemini, AI Overviews and Copilot.

Examples: Profound, AthenaHQ, Peec AI, Scrunch, Otterly, Rankscale, HubSpot AEO, Semrush AI
Toolkit.

Typical shape:

- Monthly subscription, often $99–500+ per month.
- Prompt monitoring, share-of-voice, citation tracking, competitor dashboards.
- Built for brands with an SEO/marketing team, not a local plumber.
- Onboarding, minimum contracts and English-first support are common.
- They **monitor**; most do not implement or ship fixes.

**Where AuditLift differs**

| Dimension | Monitoring platforms | AuditLift |
|---|---|---|
| Price | $99–500+/mo | $49–199 one-off, $299/mo agency |
| Output | Dashboard | Client-ready PDF + HTML + fix pack |
| Buyer | Brand marketing team | Local SMB, agency, freelancer |
| Action | “Your visibility is 12%” | “Here is the file to deploy” |
| Data | Their prompt panel | Your live crawl + measured signals |
| Cost to run | API + infra | Local machine, no API keys |

They are not direct competitors for the same budget. They are a useful **comparison anchor**:
“a monitoring platform costs $3,600 a year; this audit costs $99 and tells you what to fix”.

## 2. SEO suites and audit tools

Semrush, Ahrefs, Screaming Frog, Sitebulb, SEOptimer, Lighthouse, GTmetrix, PageSpeed Insights.

- Strong on classic SEO and performance.
- Weak or absent on `llms.txt`, AI crawler permissions, entity schema for assistants, and
  answer-first content.
- Reports are either raw data or generic PDFs; little commercial narrative.
- Pricing: free tiers to $100–500/mo.

**Where AuditLift differs**

- AI-readiness is a first-class category (20% of the score), not a bolt-on.
- The report is written for a business owner, not an SEO.
- It ships the fix files and an implementation path.
- One command, no account, no per-project setup.

## 3. Agencies and freelancers

Local web/SEO agencies sell audits as a sales tool or a paid discovery.

- Price: $500–3,000 per audit, or bundled into a retainer.
- Quality varies wildly; often a template with a few screenshots.
- Turnaround: 1–3 weeks.
- They have distribution and trust, but not a fast, consistent instrument.

**Where AuditLift fits**

- A **weapon for agencies**, not a replacement: white-label reports at $99 or $299/mo.
- A **productized service** for businesses that cannot afford an agency.
- The agency pitch is “close more deals with a better audit”, not “replace your team”.

## Positioning statement

> For local businesses and the agencies that serve them, AuditLift is a **$99 AI-readiness and
> website health audit** that produces a client-ready report and the actual fix files in under
> 24 hours — unlike monitoring platforms that cost $3,600 a year and only show dashboards, or
> agencies that take weeks and charge ten times more.

## Objection: “Isn’t this just SEO?”

No. Classic SEO asks “can Google rank this page?”. AI readiness asks “can an assistant extract,
trust and cite this fact?”. The mechanics overlap (crawlability, structure, speed) but the
deliverables differ: `llms.txt`, `sameAs` entities, FAQ passages, answer-first blocks, and
tracking which crawlers are allowed. The audit covers both, which is why it sells to SEO
buyers and to owners who have never bought SEO.

## Objection: “Won’t Google/OpenAI just fix this?”

The protocols will evolve, but the underlying requirement will not: a business must publish
clear, structured, crawlable facts. The specific file names may change; the service —
diagnose, structure, verify — persists. The engine is rule-based, so updating rules is cheap.

## What to watch

- Adoption of `llms.txt` and any official standard that replaces it.
- Whether assistants add paid placement (changes the value of organic citation).
- Google AI Overviews rollout by country and language.
- Competitor pricing moves (a $29/mo self-serve tool would compress the low end).
- Agency adoption of white-label AI audits (the fastest distribution channel).

## How to win without capital

1. **Speed**: 24-hour delivery vs weeks.
2. **Specificity**: local language, local businesses, real evidence.
3. **Action**: fix pack + implementation, not another dashboard.
4. **Distribution**: agencies and marketplaces, not paid ads.
5. **Trust**: transparent methodology and a re-audit guarantee.

## Sources and verification

Public pricing and positioning change frequently. The observations above are based on the
public pages reviewed during this build (for example, Scrunch displayed a $250/month plan at
the time of writing). Re-check competitor pricing before quoting it in sales material, and
never make unverified claims about a named competitor in public.
