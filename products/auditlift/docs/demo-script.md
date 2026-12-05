# 60-second demo script

Use this live, on a call or in a screen recording. Have a prospect's URL ready.

## 0:00 — Frame the problem

> “When someone asks ChatGPT or Perplexity for a [category] in [city], the assistant answers
> from a handful of pages it can read and trust. Let's see whether your site is one of them.”

## 0:10 — Run the audit

```bash
python3 -m auditlift audit https://PROSPECT.com --pages 12 --company "PROSPECT"
```

While it runs:

> “It's fetching the real pages, headers, certificate and DNS — about a minute for twelve pages.”

## 0:30 — Open the report

```bash
xdg-open reports/PROSPECT-*/report.html
```

Point at the cover:

> “Overall score, grade, and the three dimensions that matter most.”

## 0:45 — Show one finding

Scroll to **AI search readiness**:

> “No llms.txt. GPTBot and ClaudeBot aren't mentioned in robots.txt. No Organization schema.
> That's why assistants can't describe the business confidently.”

Click **Copy** on the snippet:

> “This is the actual file. Your developer can deploy it today.”

## 0:55 — Show the fix pack

Open `fixes/`:

> “robots.txt, llms.txt, schema, meta tags, security headers. It's not a list of advice —
> it's the implementation.”

## 1:00 — Ask for the next step

> “The full report with the fix pack is $99, delivered tomorrow. If you'd rather I implement
> the top five items, that's $299. Which is more useful?”

## Objection handling during the demo

- “We already rank on Google.” → “This is the layer above Google: whether assistants can
  quote you. Different channel, same buyer.”
- “Our developer can do this.” → “Perfect — the fix pack is for them. The audit saves them
  the diagnosis time.”
- “Can you guarantee results?” → “No. I guarantee the measurement, the fixes and a re-audit
  that proves the change.”

## Recording tips

- 1280×720, browser zoom 110%, hide bookmarks.
- Pre-run the audit so the PDF is ready; show the live run only if it is fast.
- Cut the waiting. Show the report, not the terminal.
- End on the price and the next step. No rambling.
