# UptimeWatch

**Website uptime, SSL and content-change monitoring — a $9–29/month add-on you can run from this machine.**

UptimeWatch checks a list of URLs, stores every result in SQLite and renders a clean HTML
dashboard with uptime %, response time, SSL days remaining and recent incidents. When a site
goes down or a certificate is about to expire, it writes a ready-to-send alert email.

```
$ python3 -m uptimewatch add https://example.com --name "Client" --email ops@example.com
$ python3 -m uptimewatch check
  UP   https://example.com   200  64 ms  SSL 79d
$ python3 -m uptimewatch report
  Dashboard: /.../reports/uptime.html
```

## Why it sells

- **Recurring by nature:** a site is either up or down; the buyer wants to know first.
- **Cheap to run:** one HTTP request per site per interval, SQLite, no external service.
- **Easy to explain:** “I watch your site every 5 minutes and alert you before customers do.”
- **Cross-sell:** every AuditLift/MailHealth client is a monitoring prospect.
- **White-label friendly:** the dashboard carries your name.

## Features

- HTTP status, redirects, response time
- TLS certificate expiry
- Content hash + change detection
- SQLite history, uptime %, average latency, incidents
- HTML dashboard (responsive, print-friendly)
- Alert email drafts on failure or SSL ≤ 14 days
- CLI: add, list, remove, check, report, watch, serve, doctor
- Local dashboard with “Add” and “Check now”
- 5 tests with a local fixture server

## Quick start

```bash
cd projects/uptimewatch
python3 -m uptimewatch add https://example.com --name "Example" --email you@example.com
python3 -m uptimewatch check
python3 -m uptimewatch report
xdg-open reports/uptime.html
```

Continuous checking (every 5 minutes, dashboard regenerated):

```bash
python3 -m uptimewatch watch --interval 300 --report
```

Dashboard server:

```bash
python3 -m uptimewatch serve --port 8091
# http://127.0.0.1:8091
```

## Monetisation

| Offer | Price |
|---|---|
| Setup + first month | **$49** |
| Monitoring | **$9–29/mo per site** |
| 10-site agency pack | **$99/mo** |
| White-label dashboard | **$199/mo** |

See `sales/` for copy.

## Honest limitations

- Checks run from one network location; latency and reachability vary by region.
- Content hashing flags any HTML change, including timestamps; use it as a signal, not a
  precise diff.
- No SMS/Telegram delivery out of the box — it writes `.eml` drafts you can send or wire to
  your own SMTP.
- SQLite is single-machine; for a public SaaS, move to Postgres and a scheduler.

## Cron example

```cron
*/5 * * * * cd /path/to/uptimewatch && python3 -m uptimewatch check >> check.log 2>&1
0 * * * *   cd /path/to/uptimewatch && python3 -m uptimewatch report
```
