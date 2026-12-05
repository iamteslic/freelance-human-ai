# Deployment

## Local

```bash
python3 -m mailhealth serve --port 8090 --out reports
# http://127.0.0.1:8090
```

## Public demo without an account

```bash
bash deploy/tunnel.sh
```

The script starts the app on port 8090 if needed and opens a free `trycloudflare.com` URL.
It reuses the `cloudflared` binary from `projects/auditlift/bin` when present, otherwise it
downloads it into `./bin`.

## Docker

```bash
docker build -t mailhealth .
docker run -d --name mailhealth -p 8090:8090 \
  -v "$PWD/reports:/app/reports" \
  -e MAILHEALTH_TOKEN="change-me" \
  mailhealth
```

## VPS

```bash
sudo useradd -m mailhealth
sudo -u mailhealth -H rsync -a /path/to/mailhealth/ ~/mailhealth/
```

Then run it behind nginx with TLS (the AuditLift `deploy/nginx.conf` is a good template;
change the port to 8090 and the upstream name). Use systemd `Restart=on-failure`.

## Security notes

- No mailbox access, no SMTP probing; DNS queries only.
- Rate limit: 8 checks per IP per hour (in `webui.py`).
- Set `MAILHEALTH_TOKEN` if the URL is public.
- Reports contain public DNS data; still treat them as client-confidential.
- Blacklist providers may rate-limit queries from public resolvers; the report says so.

## Limits

- One audit: ~10–20 seconds, mostly DNS and RDAP.
- Two audits run concurrently; the rest queue.
- PDF requires LibreOffice; HTML always works.
- No job persistence on restart (MVP limitation).
