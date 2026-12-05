# 10 short posts (ready to publish)

Use one per day. Replace `[city]` / `[category]` if needed. No links in the first post; add the
link in the comments or after the value. Keep the caveat when quoting the study.

---

## 1. The field-study hook

We audited 25 dental websites in one city.

Average score: 63/100.
Average AI-search readiness: 37/100.
88% had no `llms.txt`.
84% had no complete Organization schema.

Their sites are not broken. They are invisible to the machines that now answer buying
questions.

That gap is the easiest audit you will ever sell.

#AIsearch #SEO #LocalBusiness

---

## 2. The 5-minute robots check

Open `yourdomain.com/robots.txt`.

If you see:

```
User-agent: *
Disallow: /
```

…you just told every crawler, including AI assistants, to go away.

Check it. Fix it. Then add an explicit `Allow: /` for `GPTBot`, `OAI-SearchBot`,
`ClaudeBot` and `PerplexityBot` if you want citations.

Most “AI visibility” problems start with a five-line text file.

---

## 3. The H1 nobody wrote

A page with no H1 is a page that makes the machine guess.

Bad: “Welcome to our website.”
Good: “Emergency plumber in Leeds — 60-minute response, fixed £79 call-out.”

Service + place + outcome. One H1. Then H2s for the questions buyers actually ask.

It takes 20 minutes and it is the cheapest visibility win on the list.

---

## 4. llms.txt, explained in 30 seconds

`llms.txt` is a plain-text file that tells AI assistants:

- who you are,
- which pages matter,
- the canonical facts (hours, prices, service area, guarantees).

It is not magic and it is not (yet) an official standard. It is a cheap, readable map.

Publish one at `/llms.txt`. 88% of the local sites we audited did not have one.

---

## 5. Your business is not an entity (yet)

An assistant cannot confidently cite a business it cannot resolve.

The minimum viable entity:

```json
{
  "@type": "Organization",
  "name": "…",
  "url": "…",
  "logo": "…",
  "sameAs": ["Google Business Profile", "LinkedIn", "Facebook"]
}
```

Name, URL, logo, official profiles. One JSON-LD block. That is how you stop being a string
and start being a fact.

---

## 6. If it only exists in JavaScript, it does not exist

Fetch your homepage with JavaScript disabled.

If the copy disappears, most AI crawlers see an empty page. They do not wait for React to
hydrate.

Fix order:

1. Server-render the page.
2. Pre-render at build time.
3. At minimum, put the key copy and schema in the initial HTML.

A beautiful site that renders nothing is invisible to a large part of discovery.

---

## 7. The agency maths

One prospect audit: $99.
One closed client from it: $2,000–10,000.
One white-label licence: $299/month, unlimited reports.

The bottleneck is not the audit. It is sending 20 of them.

If you run an agency, the fastest new-business motion this month is:
pick a category, audit 20 local sites, email the bottom 10 with one specific finding.

---

## 8. What a $99 audit actually contains

- 100+ checks across 7 dimensions
- AI-readiness: llms.txt, crawler rules, entity schema, FAQ, JS dependency
- speed, security, accessibility, content, privacy
- a prioritised roadmap
- copy-paste files: robots.txt, llms.txt, schema, meta tags, security headers
- a re-audit to prove the change

It is not a score. It is a work order.

---

## 9. “AI search is not a real channel yet”

Maybe not for your category. But the cost of being wrong is asymmetric.

The fix is the same work you should have done for SEO anyway: clear H1s, structured data,
FAQs, fast pages, readable HTML.

If AI search grows, you are ready. If it does not, you still fixed your SEO.

That is a good bet.

---

## 10. Free audit offer (soft CTA)

I am auditing 10 [category] websites in [city] this week.

You get a one-page summary: score, the three biggest gaps, and the exact fix for each.

No call required. No obligation. First 10 replies only.

Comment “audit” or send me the URL.

---

## Posting rules

- One idea per post. No walls of text.
- Put the link in the first comment, not the body (better reach on LinkedIn).
- Do not name a real business negatively.
- Do not promise rankings or AI citations.
- Reply to every comment for the first hour.
- Reuse the best post as a carousel: one finding per slide.
