# Your website scores 55/100. Here are the five fixes that matter.

*A practical teardown for local businesses — no jargon, no redesign.*

---

Most small business websites are not “bad”. They are unfinished. They show the services, the
photos and the phone number, but they leave out the machine-readable facts that search engines
and AI assistants need.

We score sites across seven dimensions. The average local business lands around 60/100. The
gap is almost always the same five things.

## 1. The homepage has no H1

The H1 is the one sentence that tells a machine what the page is about.

Bad:

```html
<div class="hero-title">Welcome to our website</div>
```

Good:

```html
<h1>Emergency plumber in Leeds — 60-minute response, fixed call-out fee</h1>
```

One H1 per page. It should name the service, the place and the outcome. Style it with CSS,
not with a heading level.

## 2. There is no meta description

Google and other engines write their own snippet when you do not provide one. It is usually
the first random sentence on the page.

```html
<meta name="description" content="24/7 emergency plumbing in Leeds. Fixed £79 call-out, 60-minute response, 12-month guarantee. Call now.">
```

120–155 characters. Outcome, proof, call to action. Unique per page.

## 3. The business is not a machine-readable entity

Assistants need to know who you are, where you are and which profiles are official. Add one
JSON-LD block to the homepage:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Plumber",
  "name": "FastPipe",
  "url": "https://fastpipe.example/",
  "logo": "https://fastpipe.example/logo.png",
  "telephone": "+00 000 000 0000",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "12 Kirkstall Road",
    "addressLocality": "Leeds",
    "postalCode": "LS1 1AA",
    "addressCountry": "GB"
  },
  "sameAs": [
    "https://www.google.com/maps/place/…",
    "https://www.facebook.com/…",
    "https://www.linkedin.com/company/…"
  ]
}
</script>
```

This is the single highest-leverage change for AI visibility.

## 4. There is no FAQ

Assistants quote short, self-contained answers. A FAQ is the easiest way to give them one.

```html
<h2>How fast can you arrive?</h2>
<p>Within 60 minutes for emergencies in Leeds, seven days a week. The call-out fee is £79
and we confirm the total before starting work.</p>
```

Write the question the customer actually asks on the phone. Answer in 40–80 words with a
number, a timeframe or a guarantee. Mark it up with `FAQPage` schema.

## 5. The content only exists in JavaScript

Fetch the page with JavaScript disabled (or `curl` it). If the text is missing, most AI
crawlers see an empty page.

Fixes, in order of preference:

1. Server-render the page (WordPress, Astro, Next.js with SSR, plain HTML).
2. Pre-render it at build time.
3. At minimum, put the key copy and schema in the initial HTML.

A beautiful React site that renders nothing in the raw HTML is invisible to a large part of
the discovery layer.

## The order to do them

| Priority | Fix | Time | Impact |
|---|---|---|---|
| 1 | H1 + meta description | 30 min | High |
| 2 | Organization schema | 1 hour | High |
| 3 | FAQ + FAQPage schema | 2 hours | High |
| 4 | `llms.txt` + robots rules | 30 min | Medium–high |
| 5 | Server-render key content | 1 day | High |

## How to verify

Re-run a technical audit after each change. The score should move. If it does not, the change
is not in the HTML the crawler sees — usually a cache, a page builder, or a script that injects
it after load.

## What not to do

- Do not buy links to fix a 55/100. Fix the machine-readable basics first.
- Do not add ten schema types “for SEO”. Add the ones that describe the business.
- Do not hide the content behind a “Read more” that requires JavaScript.
- Do not promise rankings. Promise a measured baseline and a re-audit.

---

*A 100+ check audit finds these issues automatically and generates the files to fix them.
The first three usually take less than a day.*
