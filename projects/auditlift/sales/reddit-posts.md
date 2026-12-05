# Community posts (value first, no spam)

Post only where self-promotion is allowed. Read the rules, contribute before promoting, and
never drop a link in the first comment unless asked.

---

## Post 1 — r/SEO / r/bigseo / r/TechSEO

**Title:** I audited 25 local business sites for AI-search readiness. Most failed the basics.

**Body:**

> I ran a small audit on 25 dental practice websites in one city to see whether they can be
> cited by AI assistants. Results (one page per site, same checks as a paid audit):
>
> - Average overall score: 63/100
> - Average AI-search readiness: 37/100
> - 88% had no `llms.txt` at all
> - 84% had no complete Organization entity with `sameAs`
> - 76% had no question-and-answer content
> - 72% had no meta description
> - 60% had no single H1
> - 44% rendered most content with JavaScript, leaving under 200 words in raw HTML
>
> The technical SEO basics were also weak: missing meta descriptions, multiple H1s, no
> canonical, no security headers.
>
> The interesting part: most owners think they have an “SEO problem”. They actually have a
> **machine-readability** problem. Assistants can't cite what they can't parse.
>
> Happy to share the checklist I used (no link, just the list) if useful.

Then paste the checklist in the comments. Mention your tool only if someone asks.

---

## Post 2 — r/smallbusiness / r/Entrepreneur

**Title:** Free website check: the 5 things that cost you customers (and take 20 minutes to fix)

**Body:**

> I audit websites for a living. These five issues show up in almost every small business site
> and are cheap to fix:
>
> 1. **No H1.** Search engines and AI assistants can't tell what the page is about.
> 2. **No meta description.** Google writes its own, usually badly.
> 3. **HTTP, not HTTPS.** Browsers warn visitors; payments are impossible.
> 4. **No privacy policy.** Required in the EU/UK and by most payment providers.
> 5. **Content hidden behind JavaScript.** ChatGPT and Perplexity see an empty page.
>
> You can check 1–3 in five minutes with view-source. For 4–5, ask your developer or run a
> free audit tool.
>
> If you want, drop your URL and I'll tell you the top issue — no charge, no DM required.

Fulfil the free checks in public; it builds credibility and inbound leads.

---

## Post 3 — r/webdev / r/web_design

**Title:** I built a 104-check audit engine that outputs a white-label PDF. Here's the architecture.

**Body:**

> Stack: Python stdlib + requests + BeautifulSoup + matplotlib + LibreOffice.
>
> - Polite crawler (robots.txt, per-host delay, page cap)
> - 7 analysers: SEO, AI readiness, perf, security, a11y, content, compliance
> - Measured, not estimated: warm TTFB, asset bytes, TLS expiry, SPF/DMARC, exposed files
> - Flat-ODF → PDF for full layout control without ReportLab/WeasyPrint
> - HTML report is a single self-contained file
> - Fix-pack generator outputs robots.txt, llms.txt, schema, nginx/Apache headers
>
> Happy to answer questions about the ODF/PDF pipeline or the scoring model. Not linking the
> product here — just sharing what I learned.

This post builds authority and often generates DMs from agencies.

---

## Post 4 — local Facebook group

**Title:** I'll check your website for free this week (5 spots)

**Body:**

> Hi everyone — I run a small website audit service for local businesses. This week I'm doing
> five free checks: I'll look at your site and send a one-page summary of the top three issues
> (speed, security, Google/AI visibility). No obligation, no sales call unless you ask.
>
> Comment “check” with your website and I'll reply with the first finding. First five only.

Deliver publicly and quickly; the thread becomes social proof.

---

## Rules

- Never post the same text in multiple subreddits on the same day.
- Disclose that you sell the service when relevant.
- Do not DM people who didn't ask.
- Answer questions for free; the paid offer comes later.
- If a mod removes a post, apologise and don't repost.
- Keep the “free” promise genuinely free — no bait-and-switch.
