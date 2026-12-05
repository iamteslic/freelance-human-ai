# We audited 25 dental websites in Demo City for AI readiness. Here is what we found.

*Field notes from a small, directional study — and what any local business can copy.*

---

When someone asks ChatGPT, Claude or Perplexity “best dentist in Demo City”, the assistant does
not browse ten blue links. It answers from a handful of pages it can read, trust and quote.

We wanted to know how prepared local dental practices actually are for that channel. So we
took 25 practices with a website, found through OpenStreetMap, and ran the same 104-check
audit we use for paying clients. One page per site, same thresholds, no manual tweaking.

## The headline

| Metric | Result |
|---|---|
| Average overall score | **63/100** |
| Average AI-search readiness | **37/100** |
| Best score | 81/100 |
| Worst score | 51/100 |
| Sites below 60 | 48% |

The websites are not broken. They load, they have services and photos, and several are
visually good. They are simply **hard for machines to understand**.

## What almost nobody has

- **84% have no complete Organization entity** — no schema that states the legal name, URL,
  logo and official profiles in one place.
- **68% have no JSON-LD on the homepage** and no business/page-level schema.
- **76% have no question-and-answer content** — no FAQ passages an assistant can quote.
- **88% have no `llms.txt`**, the emerging convention that gives assistants a curated map of
  the site.
- **44% render most of their content with JavaScript**, leaving under 200 words in the raw
  HTML. Crawlers that do not execute JavaScript see almost nothing.

Those five gaps are the difference between “a website” and “a source an AI can cite”.

## The boring problems are still there

- **72%** have a missing or weak meta description.
- **60%** have no single H1.
- **60%** have no usable XML sitemap.
- **96%** have no HSTS header.
- **64%** have no Content-Security-Policy.
- **56%** have no DMARC record, which means their domain can be spoofed in invoice emails.

None of these require a redesign. Most are an afternoon of work for a competent developer.

## What the best site did differently

The highest-scoring site (81/100) was not the prettiest. It had:

1. A clear H1 with the service and city.
2. A complete Organization schema with `sameAs` links to its Google Business Profile and
   Facebook page.
3. An FAQ with real patient questions and short answers.
4. Server-rendered content — the text was in the HTML, not behind a script.
5. Security headers and a sitemap.

That is the entire playbook. It is not glamorous, and it is exactly what assistants need.

## What to do this week

If you run a local business, do these five things in order:

1. **Add one H1** that states the service, city and outcome.
2. **Write a 40–80 word answer** to each of the five questions patients ask on the phone.
   Mark them up with `FAQPage` schema.
3. **Publish an `Organization` block** with name, URL, logo, phone, address and `sameAs`.
4. **Add `/llms.txt`** with a one-paragraph description and links to your key pages.
5. **Test with JavaScript disabled.** If the page is empty, ask your developer to
   server-render it.

Then re-run the audit. You should see the AI-readiness score move first, then the overall.

## What this means for agencies

Every one of these 25 sites is a legitimate prospect for a $99 audit and a $500–2,500 fix
project. The sales conversation is simple because the evidence is public and specific:
“You are #14 of 25 in AI readiness; here are the three files to fix it.”

The full methodology is in the report. If you want the dataset or a version for your city,
the audit engine is available as a white-label kit.

---

*Sample: 25 dental practices in Demo City with a website, found via OpenStreetMap (ODbL).
One page per site, audits run in December 2026. This is a convenience sample, not a
statistically representative study. Scores reflect the public site at the time of the audit.*
