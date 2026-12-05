# What AuditLift checks, and how

Clients ask “what did you actually do?”. This page answers that in plain language, and is
safe to send with a proposal.

## Principles

1. **Public data only.** The crawler reads pages, headers and DNS records that anyone can
   read. No logins, no private areas, no exploitation.
2. **Identify and rate-limit.** The user agent is a normal browser string plus an
   `AuditLift` identifier. Requests are spaced per host; pages are capped.
3. **Measure, don't guess.** Response time, asset bytes, TLS expiry, SPF/DMARC and exposed
   files are fetched live. Findings show the evidence.
4. **Explain the commercial impact.** Every check says why it matters and what to do.
5. **State the limits.** No headless browser, no field Core Web Vitals, no legal advice.

## The seven dimensions

### 1. Search foundations (22%)

- Title and meta description presence, length and uniqueness
- Exactly one H1 and a sensible heading outline
- Canonical tags, indexability (`noindex`), robots.txt
- XML sitemap presence and URL count
- Internal linking and crawlable pages
- Open Graph and X/Twitter cards
- JSON-LD structured data and parse errors
- Image alt coverage and dimensions
- Thin content and duplicate titles
- Broken links (sampled)
- HTTP status, redirects, 404 handling, host consistency
- Mobile viewport and favicon

### 2. AI search readiness (20%)

- `/llms.txt` and `/llms-full.txt`
- `robots.txt` rules for GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-User,
  PerplexityBot, Perplexity-User, Google-Extended, Applebot-Extended, CCBot and others
- Organization / LocalBusiness entity with name, url, logo, `sameAs`
- Page-level schema: FAQPage, Article, Product, Service, BreadcrumbList, Review
- Question-and-answer content and FAQ markup
- Semantic landmarks and text available without JavaScript
- Answer-first summaries (TL;DR, key takeaways)
- Author bylines and machine-readable dates
- Content freshness
- Citation-ready facts, numbers and authoritative outbound links
- Contact details and brand consistency

Why it matters: assistants assemble answers from extractable facts. If the facts are not in
the HTML, the business cannot be cited.

### 3. Speed and delivery (14%)

- Warm time to first byte (a second request, so DNS/TLS do not inflate it)
- HTML document size
- gzip/Brotli compression
- Cache-Control on CSS/JS
- Measured CSS + JS transfer weight
- Render-blocking stylesheets and scripts in `<head>`
- Third-party hosts
- Image formats (WebP/AVIF/SVG) and lazy loading
- DOM size estimate
- HTTP/2 or HTTP/3 via ALPN
- Font file count
- Redirect chain
- CDN detection
- Inline script size
- The heaviest assets, listed

### 4. Security and trust (16%)

- HTTPS and HTTP fallback
- HSTS, CSP, X-Content-Type-Options, X-Frame-Options/frame-ancestors, Referrer-Policy,
  Permissions-Policy
- TLS certificate validity and days to expiry
- SPF and DMARC (and MX presence)
- Public exposure of `.git/config`, `.env`, `wp-config.php.bak`, backups, `.DS_Store`,
  `phpinfo.php`, `server-status`
- Cookie flags (Secure, HttpOnly, SameSite)
- Mixed content
- Form actions over HTTP
- Obvious API keys or private keys in the homepage source
- `security.txt`
- Version disclosure in headers

The exposure checks are **read-only GET requests to common public paths**. They do not
attempt to log in, exploit, or download data beyond a few kilobytes used to confirm a
signature.

### 5. Accessibility (9%)

- Form labels and `aria-label`
- Generic link text (“click here”)
- Heading order
- iframe titles
- Zoom disabled via viewport
- Skip link / main landmark
- Table headers
- `aria-hidden` containers with focusable children
- Positive `tabindex`
- Autocomplete on email/password
- Semantic landmarks

Rendered contrast and keyboard traps require a browser and are out of scope for the static
audit; the report says so.

### 6. Content and conversion (12%)

- Specific value proposition in the H1
- Calls to action
- Contact details and contact page
- Testimonials, reviews, case studies, guarantees, logos
- Pricing transparency
- FAQ
- Blog/resources
- Flesch reading ease (English)
- Homepage length
- About/team page
- Local signals (address, map, LocalBusiness schema)
- Quantified claims

### 7. Privacy and compliance (7%)

- Privacy policy, terms, cookie policy, accessibility statement
- Consent management platform detection
- Trackers firing without a consent layer
- Forms with a privacy notice
- `ads.txt` when advertising is present
- CCPA language
- Imprint / legal identity

This is a technical signal review, **not legal advice**. A lawyer should confirm compliance.

## Scoring

Each check has a weight. Status maps to a score: Pass = 100, Warning = 55, Fix = 0,
Info = ignored. Category score = weighted average. Overall = weighted average of categories.

Grades: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, E ≥ 45, F < 45.

Benchmarks are conservative SMB averages used for context, not a scientific sample. They are
documented in `auditlift/score.py` and can be adjusted.

## Reproducibility

Every report includes the URLs checked, the number of requests, the technology detected,
the robots.txt as served, and the AI crawler states. Re-running the same audit on an
unchanged site produces the same result (except timing measurements).

## What would make the audit wrong

- A bot wall or cookie interstitial served instead of the page.
- Content rendered only in a browser (JavaScript) — we flag it, but we cannot see it.
- Geo-specific content served to a different country.
- A site changing during the crawl.

When in doubt, the report shows the evidence so the client can verify it.
