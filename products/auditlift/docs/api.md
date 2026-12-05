# Local API (web app)

Base URL: `http://127.0.0.1:8080` (or your deployment).

## Authentication

By default no token is required. Set `AUDITLIFT_TOKEN` (or `--token`) to require one:

```http
X-Audit-Token: your-token
```

or include `"token": "your-token"` in the JSON body.

## Start an audit

```http
POST /api/audit
Content-Type: application/json

{"url": "https://example.com"}
```

Response:

```json
{"id": "54d966688239", "status": "queued"}
```

Validation:

- `url` must be `http` or `https`, with a public host.
- Private, loopback, link-local and reserved addresses are rejected (SSRF guard).
- Rate limit: 5 audits per IP per hour by default.
- Body limit: 100 KB.

## Poll status

```http
GET /api/status/{id}
```

```json
{
  "status": "done",
  "progress": "Done — 54.5/100 (E)",
  "report": "/report/54d966688239",
  "pdf": "/report/54d966688239.pdf",
  "json": "/report/54d966688239.json",
  "error": "",
  "score": 54.5,
  "grade": "E"
}
```

`status` is one of `queued`, `running`, `done`, `error`.

## Fetch the artifacts

```http
GET /report/{id}          # HTML (no-store)
GET /report/{id}.pdf      # PDF
GET /report/{id}.json     # structured result
```

The JSON includes the full check list, category scores, technology, TLS, DNS,
AI crawler states and warnings.

## Samples and static files

```http
GET /files/samples/01-python-org/report.html
GET /assets/report-p1.png
GET /privacy
GET /health
```

`/files/` is restricted to the reports output directory and `samples/`.

## Limits and queue

- Two audits run concurrently; the rest queue.
- Each web audit is capped at 14 pages (1 page in `AUDITLIFT_PUBLIC=1` mode).
- Reports are persisted in `reports/jobs/_jobs.json` and survive restarts.

## Environment

| Variable | Default | Meaning |
|---|---|---|
| `AUDITLIFT_TOKEN` | empty | Require a token for new audits |
| `AUDITLIFT_PUBLIC` | empty | Free-checker mode: 1 page, HTML only, watermark |
| `AUDITLIFT_VERBOSE` | empty | Log every HTTP request |
| `MPLCONFIGDIR` | `.cache/mpl` | Matplotlib cache |

## Example (curl)

```bash
ID=$(curl -s -X POST localhost:8080/api/audit \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')

for i in $(seq 1 30); do
  curl -s localhost:8080/api/status/$ID
  sleep 2
done
```
