# Deployment

Three levels, from “demo in 2 minutes” to “public SaaS”.

---

## Option 0 — Local + free public tunnel (recommended to start)

No account, no domain, no card.

```bash
cd /home/iamteslic/Загрузки/bussines_idea_plan_solution/projects/auditlift
bash deploy/tunnel.sh
```

The script:

1. starts `python3 -m auditlift serve` on port 8080 if it is not already running;
2. downloads `cloudflared` into `./bin` on first use;
3. prints a public `https://….trycloudflare.com` URL.

The URL lives while the terminal is open. Use it for demos, marketplace buyers and
prospects. The app already blocks private IPs, rate-limits audits and keeps jobs in memory.

### Troubleshooting quick tunnels

- If the log shows QUIC timeouts, the script already forces `--protocol http2`. You can also
  try `CF_PROTOCOL=quic`.
- If the public URL returns **502/530**, wait 30–60 seconds after “Registered tunnel
  connection” and reload. The edge sometimes publishes the hostname before the connector is
  ready.
- If it still fails, the network blocks the tunnel edge. Use Docker on a VPS/PaaS instead, or
  run the app locally during a screen-share (the report files are still shareable).
- The URL changes every time you restart the tunnel. For a stable hostname, create a free
  Cloudflare account and a named tunnel:

```bash
cloudflared tunnel login
cloudflared tunnel create auditlift
cloudflared tunnel route dns auditlift audit.example.com
cloudflared tunnel run --url http://127.0.0.1:8080 auditlift
```

For a stable URL and custom domain, create a free Cloudflare account, add the domain and use a
named tunnel (`cloudflared tunnel create auditlift`). That is optional; the quick tunnel works
for selling today.

---

## Option 1 — Docker (any VPS or PaaS)

```bash
docker build -t auditlift .
docker run -d --name auditlift -p 8080:8080 \
  -v "$PWD/reports:/app/reports" \
  -v "$PWD/brand.json:/app/brand.json:ro" \
  -e AUDITLIFT_TOKEN="change-me" \
  auditlift
```

Or:

```bash
docker compose up -d
```

The image includes LibreOffice for PDF generation. Without a volume, reports disappear when
the container is recreated.

### Render / Railway / Fly.io

- **Render**: New → Web Service → Docker → this repository. Health check `/health`.
  Free instances sleep; PDF generation needs ~1 GB RAM.
- **Railway**: Deploy from Dockerfile; add a persistent volume mounted at `/app/reports`.
- **Fly.io**: `fly launch --dockerfile Dockerfile`, set `min_machines_running = 1` if you
  want instant demos, mount a volume at `/app/reports`.

Set `AUDITLIFT_TOKEN` to a random string if the URL is public. The landing page stays public;
`POST /api/audit` then requires the token in the JSON body or `X-Audit-Token` header.

---

## Option 2 — VPS with systemd + nginx

```bash
sudo useradd -m auditlift
sudo -u auditlift -H bash -c 'git clone <your-copy> ~/auditlift'   # or rsync this folder
sudo cp deploy/auditlift.service /etc/systemd/system/auditlift@.service
sudo systemctl enable --now auditlift@auditlift
```

Copy `deploy/nginx.conf` to `/etc/nginx/sites-available/auditlift`, replace the domain,
enable it, then:

```bash
sudo certbot --nginx -d audit.example.com
sudo nginx -t && sudo systemctl reload nginx
```

The unit hardens the service (`NoNewPrivileges`, `ProtectSystem`, writable only for reports).

---

## Option 3 — Static landing page only (no server)

If you only need a brochure site with a payment/booking link:

```bash
python3 -m auditlift landing --out landing/index.html
```

Then drag the `landing/` folder into **Netlify Drop** (free, no account needed to start) or
upload it to any static host. The form falls back to `mailto:` when no API endpoint is set.

To point the form at a hosted AuditLift instance:

```bash
python3 -m auditlift landing --endpoint https://audit.example.com/api/audit --out landing/index.html
```

---

## Configuration

### brand.json

```json
{
  "name": "Your Studio",
  "tagline": "Websites that get found",
  "color": "#1F5EFF",
  "ink": "#0B1B33",
  "website": "https://example.com",
  "email": "hello@example.com",
  "phone": "+00 000 000 0000",
  "address": "Street 1, City",
  "cta_title": "Want us to fix everything in this report?",
  "cta_text": "Book a 15-minute call and we'll implement the top five items this week.",
  "cta_url": "https://cal.com/your-handle/15min",
  "show_powered_by": false
}
```

### Environment variables

| Variable | Effect |
|---|---|
| `AUDITLIFT_TOKEN` | Requires a token for new audits |
| `AUDITLIFT_VERBOSE` | Enables HTTP request logs |
| `MPLCONFIGDIR` | Matplotlib cache (defaults to `.cache/mpl`) |

### Limits

- One audit: 14 pages by default in the web app (CLI supports more).
- Two audits run concurrently; the rest queue.
- Rate limit: 5 audits per IP per hour (in-memory).

Tune in `auditlift/webui.py` (`POOL`, `_rate_ok`, `AuditOptions`).

---

## Security notes

- **SSRF protection**: `_is_public_url` resolves the host and rejects private, loopback,
  link-local, reserved and multicast addresses. Keep this if you expose the app publicly.
- **No auth by default**: reports are accessible by random 12-hex job IDs. For sensitive
  client work, run locally or add the token and a reverse-proxy login.
- **Data**: reports contain only public website data. Store them on an encrypted disk if you
  handle client information.
- **Abuse**: keep the rate limit; a public audit endpoint can be used to generate load on
  third-party sites. Do not remove it.
- **Updates**: run `pip install -U -r requirements.txt` monthly; rebuild the Docker image.

---

## Backups

- `reports/` — reports, history DB and fix packs. Back up weekly.
- `leads/` — prospect lists. Treat as business data; delete on request.
- `brand.json` — trivial to recreate.

```bash
tar czf auditlift-backup-$(date +%F).tgz reports leads brand.json
```

---

## Recurring client monitoring

The easiest recurring offer: **$49/month per client** for a monthly re-audit, a progress
email and a fresh fix list.

1. Create `clients.csv`:

   ```csv
   url,company,email
   https://client-one.example,Client One,hello@client-one.example
   https://client-two.example,Client Two,office@client-two.example
   ```

2. Run it manually:

   ```bash
   python3 -m auditlift monitor clients.csv --out reports/monitor --pages 15 --brand brand.json
   ```

   You get `monitor-summary.csv/.md`, a fresh PDF per client and a ready-to-send `.eml` draft
   with the score delta, fixed items and remaining issues.

3. Schedule it monthly with cron:

   ```cron
   0 8 1 * * /path/to/auditlift/deploy/weekly-monitor.sh /path/to/clients.csv >> /path/to/reports/monitor/cron.log 2>&1
   ```

4. Review the drafts, personalise the first line, attach the PDF, send. Do not automate the
   sending until you have a verified opt-in list and a real unsubscribe process.

The comparison is stored in `reports/monitor/_history.db`, so every run shows what improved
and what regressed.

---

## Health check

```bash
curl -s https://audit.example.com/health
# {"ok": true, "jobs": 3}
```

If PDFs fail, check `soffice --version` inside the environment. The HTML report is still
generated; the engine adds a warning instead of failing the whole audit.
