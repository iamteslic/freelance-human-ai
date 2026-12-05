# LeadForge

**Find local businesses, score their digital trust across three products, and get ready-to-send outreach.**

LeadForge takes a city + category, pulls businesses with websites from OpenStreetMap, then runs:

- **AuditLift** — website health + AI-readiness score (1 page)
- **MailHealth** — email authentication/domain trust score
- **AccessCheck** — EAA/WCAG readiness score (3 pages)

It combines them into a **Digital Trust Score** (website 40%, email 30%, accessibility 30%),
sorts prospects **worst-first**, writes a one-page snapshot per business and a personalised
email draft.

```
$ python3 -m leadforge scan "Demo City, Poland" --category dentist --limit 5
  5 prospects with websites
    #  Digital   Web  Email  Access  BUSINESS
    1       58  54.8   56.7    62.6  Dentalking
    2       59  51.7   82.4    43.9  Centrum Zdrowego Uśmiechu
    ...
  Leaderboard: leads/prospects-.../prospects.html
```

## Why it sells

- A business owner sees **three numbers** and three concrete problems in one page.
- An agency gets a **prioritised prospect list** and the first email written for them.
- It turns four products into one **lead-generation service** that needs no ad budget.
- The data is public (OSM + public pages), and every score is verifiable.

## Outputs

```
leads/prospects-<city>-<category>-<date>/
├── prospects.html      # leaderboard, worst-first
├── prospects.csv/.json
├── snapshots/<domain>.html   # one page per prospect
├── snapshots/<domain>.pdf    # attachment-ready snapshot
└── drafts/<domain>.txt       # personalised email
```

## Quick start

```bash
cd projects/leadforge
python3 -m leadforge doctor
python3 -m leadforge scan "Demo City, Poland" --category dentist --limit 5
# faster: --no-access   (skip the accessibility crawl)
# fuller: --blacklists  (add DNSBL checks to the email score)
# parallel: --workers 3 (default 2; 4 max)
# no attachments: --no-pdf
```

Open `prospects.html` and the `snapshots/` folder.

Or run the local web app:

```bash
python3 -m leadforge serve --port 8093
# http://127.0.0.1:8093
```

Pick a city/category, choose whether to include the accessibility crawl, and the scan runs in
the background. When it finishes you get the leaderboard and CSV download in the browser.

## Monetisation

| Offer | Price |
|---|---|
| **Prospect Pack 20** (20 businesses + scores + snapshots + drafts) | **$99** |
| Prospect Pack 50 | **$199** |
| City/category benchmark report | **$149** |
| Agency monthly (2 packs + white-label) | **$299/mo** |
| Done-with-you outreach setup | **$499** |

See `sales/` for the pitch, email and objections.

## Scoring

```
digital = 0.40 * website + 0.30 * email + 0.30 * accessibility
```

If accessibility is disabled or a source fails, the weights re-normalise over the available
scores. Grades: A ≥90, B ≥80, C ≥70, D ≥60, E ≥45, F <45.

## Honest limitations

- One page per website is a sample, not a full audit. Use the full product before selling a fix.
- Some sites block automated access; those rows show missing scores.
- Email checks use public DNS only; inbox placement is not tested.
- Accessibility is a static review, not a certification.
- Business data © OpenStreetMap contributors (ODbL). Outreach must follow GDPR/CAN-SPAM.

## White-label

Edit `brand.json` (name, colour, email, website, footer) and every snapshot, leaderboard and
draft uses it. This is the agency tier.

## Tests

```bash
python3 tests/run_tests.py
```

5 tests cover scoring, grading, snapshots, drafts and CSV/HTML output. Parallel scanning and
PDF snapshots are exercised manually on the sample pack.
