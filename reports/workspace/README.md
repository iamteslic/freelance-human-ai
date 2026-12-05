# IT Studio — autonomous product portfolio

> Исторический снимок на 2026-12-05. Актуальная структура — в корне репозитория (`projects/`, `portfolio/`, `kworks/`).

This workspace contains revenue-ready software products built and validated on this machine.
Each product lives in its own folder under `projects/`, with its own README, tests, sales kit
and deployment notes.

| Project | Folder | Status | Model |
|---|---|---|---|
| **AuditLift** — website health & AI-readiness audits | `projects/auditlift/` | ✅ Built, tested, samples, sales kit | $49–199 one-off, $299/mo agency, $49/mo monitoring |
| **MailHealth** — email deliverability & domain trust audits | `projects/mailhealth/` | ✅ MVP built, tested, samples, sales kit | $49–99 one-off, $29/mo monitoring |
| **UptimeWatch** — uptime, SSL & content monitoring | `projects/uptimewatch/` | ✅ MVP built, tested, dashboard, sales kit | $9–29/mo, $99/mo agency |
| **AccessCheck** — EAA/WCAG readiness + statement generator | `projects/accesscheck/` | ✅ MVP built, tested, samples, sales kit | $99–399 one-off, $99/mo monitoring |
| **LeadForge** — local prospects scored across all three | `projects/leadforge/` | ✅ MVP built, tested, 5-prospect sample | $99–199 per pack, $299/mo agency |
| Market scan / next ideas | `PORTFOLIO.md` | ongoing | — |

## Start with

```bash
cd projects/auditlift
python3 -m auditlift doctor
python3 -m auditlift audit https://example.com --pages 1 --company "Demo Client"
xdg-open reports/example.com-*/report.html
```

Read `projects/auditlift/START-HERE.md` for the 10-minute launch plan.
The one-page sales site is `site/index.html`; drag `site/` into Netlify Drop to publish.

## Rules of the workspace

- Each project is self-contained: code, tests, docs, sales material, deployment.
- GitHub backup: this repository.
- No paid APIs or accounts are required to build or run an MVP.
- Disk budget: 30 GB across the workspace.
- Legal: public data only, respect robots.txt and rate limits, no exploitation, no spam.

## Why these products

The selection filter is deliberately narrow:

1. **A painful, measurable problem** a business already knows it has.
2. **Zero marginal cost** to deliver (local compute, public data, no API keys).
3. **A report or file the buyer can forward** (not another dashboard).
4. **A recurring angle** (monitoring, re-audit, white-label).
5. **Sellable in one conversation** by a solo operator.

See `PORTFOLIO.md` for the market scan, `RESEARCH-2026.md` for adjacent opportunities
(EAA, NIS2, e-invoicing, AI Act) and `OFFERS.md` for the cross-product bundles and pricing.
