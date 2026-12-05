# The robots.txt change that lets AI assistants read your site

*Most sites do not block AI crawlers. Some do it by accident. Here is how to check and fix it
in five minutes.*

---

There is a persistent myth that AI assistants “just know” what is on your website. They do
not. They fetch pages with crawlers such as `GPTBot`, `ClaudeBot`, `PerplexityBot` and
`OAI-SearchBot`, and they obey `robots.txt`.

If your robots file blocks those agents — or if a plugin added a blanket rule you never
noticed — the business is invisible to that channel, no matter how good the site is.

## 1. Check what your robots.txt says

Open:

```
https://yourdomain.com/robots.txt
```

Look for blocks like:

```
User-agent: *
Disallow: /
```

That blocks everyone. Or:

```
User-agent: GPTBot
Disallow: /
```

That blocks OpenAI’s crawler specifically. Sometimes a security plugin adds this to “protect”
content, or a developer copies a template without reading it.

## 2. Decide what you want

There are two different decisions:

- **Training crawlers** (e.g. `GPTBot`, `CCBot`) may use your content to train models.
- **Answer/retrieval crawlers** (e.g. `OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`,
  `Claude-User`) fetch pages to answer a user's question and cite the source.

Blocking training is a legitimate policy choice. Blocking retrieval usually just makes the
business uncitable. Most local businesses want the second group allowed.

## 3. Add explicit rules

A minimal, safe file for a business that wants citations:

```
User-agent: *
Allow: /
Disallow: /admin/
Disallow: /cart/
Disallow: /checkout/

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: https://yourdomain.com/sitemap.xml
```

Replace the domain. Keep the admin/cart disallows; they are good hygiene.

## 4. Verify

Use a robots tester or simply fetch the file in an incognito window. Then ask an assistant a
question your business should answer and see whether it cites you. It can take days or weeks
for an index to update; the audit measures readiness, not instant rankings.

## 5. Do not forget `llms.txt`

`robots.txt` grants permission. `llms.txt` provides context. A good file is short:

```
# Acme Dental

> Family and cosmetic dentistry in Demo City, open Mon–Sat, with same-day emergency slots.

## Key pages
- [Services](https://acme.example/services): implants, orthodontics, whitening
- [Pricing](https://acme.example/pricing): consultation 100 zł, implant from 2,900 zł
- [Contact](https://acme.example/contact): phone, address, hours

## Facts
- Founded: 2009
- Languages: Polish, English
- Guarantee: 5 years on implants
```

This is the file an assistant can read in one request instead of guessing from your homepage.

## The bigger point

Technical files are necessary but not sufficient. An assistant also needs:

- a clear entity (name, location, `sameAs` profiles),
- extractable answers (FAQ passages, short summaries),
- content that exists without JavaScript,
- signals of trust (reviews, dates, authors).

`robots.txt` is the door. The rest of the house still has to be worth entering.

---

*This is one of the checks in the AuditLift report. The fix pack generates a
`robots.txt`, `llms.txt`, schema, sitemap and security headers from the live site.*
