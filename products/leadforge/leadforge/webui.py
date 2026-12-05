"""Local web app for LeadForge scans."""
from __future__ import annotations

import html
import json
import os
import threading
import time
import urllib.parse
import uuid
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Dict, List

from .engine import scan

JOBS: Dict[str, dict] = {}
RATE: Dict[str, List[float]] = {}
LOCK = threading.Lock()
POOL = ThreadPoolExecutor(max_workers=1)
OUT = "leads"


def landing_html() -> str:
    return """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>LeadForge — scored local prospects</title>
<meta name="description" content="Find local businesses and score their website, email and accessibility. Get a worst-first prospect list, snapshots and first emails.">
<style>
:root{--a:#1F5EFF;--ink:#0B1B33;--line:#DDE3EC;--muted:#5A6B85;--bg:#F5F7FC}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.6}
a{color:inherit;text-decoration:none} .wrap{max-width:1060px;margin:0 auto;padding:0 24px}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 0}
.brand{display:flex;gap:10px;align-items:center;font-weight:800;font-size:17px}
.mark{width:30px;height:30px;border-radius:9px;background:linear-gradient(135deg,#1F5EFF,#4338CA);color:#fff;display:grid;place-items:center;font-weight:800;font-size:12px}
.links{display:flex;gap:20px;align-items:center;font-size:14px;color:var(--muted)}
.btn{border:1px solid var(--line);background:#fff;border-radius:9px;padding:10px 16px;font-weight:700;font-size:14px;cursor:pointer}
.btn.primary{background:var(--a);border-color:var(--a);color:#fff}
.hero{padding:58px 0 40px} .grid{display:grid;grid-template-columns:1.05fr .95fr;gap:40px;align-items:center}
.eyebrow{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--a)}
h1{font-size:48px;line-height:1.06;letter-spacing:-.04em;margin:12px 0 14px} .lede{font-size:18px;color:#40536D;max-width:560px}
form{display:grid;grid-template-columns:1.2fr .8fr .5fr auto;gap:8px;margin-top:24px;max-width:700px}
input,select{padding:12px 13px;border:1px solid #CFD8E6;border-radius:9px;font-size:14px;background:#fff;outline:none}
input:focus,select:focus{border-color:var(--a);box-shadow:0 0 0 4px rgba(31,94,255,.12)}
.check{grid-column:1/-1;font-size:12.5px;color:var(--muted);display:flex;gap:8px;align-items:center}
.note{font-size:12.5px;color:var(--muted);margin-top:10px}
.panel{background:linear-gradient(160deg,var(--ink),#16325C 60%,var(--a));border-radius:20px;padding:24px;color:#fff;box-shadow:0 30px 60px -30px rgba(11,27,51,.5)}
.panel .t{display:flex;justify-content:space-between;font-size:11px;color:#9DB5E8;text-transform:uppercase;letter-spacing:.08em}
.panel h3{margin:10px 0 2px;font-size:20px} .big{font-size:58px;font-weight:800;letter-spacing:-.05em;line-height:1}
.rows{margin-top:14px;display:flex;flex-direction:column;gap:7px;font-size:12px;color:#C9D7F2}
.row{display:grid;grid-template-columns:1fr 40px;gap:8px;align-items:center}
.track{height:7px;background:#223C66;border-radius:99px;overflow:hidden;margin-bottom:3px} .track i{display:block;height:7px;border-radius:99px}
.job{display:none;margin-top:14px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px;max-width:700px}
.job.show{display:block} .prog{font-family:ui-monospace,monospace;font-size:11.5px;color:var(--muted);max-height:150px;overflow:auto;white-space:pre-wrap}
section{padding:46px 0} h2{font-size:30px;letter-spacing:-.03em;margin:0 0 6px} .sub{color:var(--muted);max-width:650px;margin-bottom:20px}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:14px} .card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}
.card h3{font-size:16px;margin:0 0 5px} .card p{font-size:13.5px;color:#4A5D76;margin:0}
.ic{width:32px;height:32px;border-radius:9px;background:#EEF2FF;color:var(--a);display:grid;place-items:center;font-weight:800;margin-bottom:10px}
.cta{background:linear-gradient(135deg,var(--ink),var(--a));color:#fff;border-radius:18px;padding:32px;display:flex;justify-content:space-between;gap:20px;align-items:center}
.cta h2{color:#fff} .cta p{color:#DCE6FA;margin:0;max-width:600px}
footer{border-top:1px solid var(--line);padding:22px 0 44px;color:var(--muted);font-size:12px}
@media(max-width:900px){.grid,.cards{grid-template-columns:1fr}form{grid-template-columns:1fr}h1{font-size:34px}.cta{flex-direction:column;align-items:flex-start}}
</style></head><body><div class="wrap">
<nav><a class="brand" href="/"><span class="mark">LF</span>LeadForge</a><div class="links">
<a href="#what">How it works</a><a href="/files/samples/prospects-demo/prospects.html" target="_blank">Sample pack</a>
<a class="btn primary" href="mailto:hello@leadforge.example">Order a pack</a></div></nav>
<header class="hero"><div class="grid"><div><div class="eyebrow">Local prospect engine</div>
<h1>Find your next 20 clients — already scored.</h1>
<p class="lede">Pick a city and category. Get local businesses scored on website, email trust and accessibility,
sorted worst-first, with a one-page snapshot and the first email for each.</p>
<form id="f"><input id="place" placeholder="City, Country" aria-label="City" required>
<select id="cat" aria-label="Category">
<option value="dentist">Dentist</option><option value="doctor">Doctor</option><option value="lawyer">Lawyer</option>
<option value="accountant">Accountant</option><option value="plumber">Plumber</option><option value="electrician">Electrician</option>
<option value="builder">Builder</option><option value="restaurant">Restaurant</option><option value="hotel">Hotel</option>
<option value="real_estate">Real estate</option><option value="car_repair">Car repair</option><option value="hairdresser">Hairdresser</option>
<option value="gym">Gym</option><option value="veterinary">Veterinary</option><option value="marketing">Marketing</option><option value="it">IT</option>
</select><input id="limit" type="number" min="1" max="25" value="10" aria-label="Number of prospects">
<button class="btn primary">Scan</button>
<label class="check"><input id="access" type="checkbox"> Include accessibility crawl (slower, adds the third score)</label></form>
<div class="note">Public data only · OSM attribution · reports stay on this instance · scans take 1–3 minutes for 10 leads</div>
<div class="job" id="job"><b>Scanning…</b><div class="prog" id="p">Starting</div><div id="r" style="margin-top:8px"></div></div></div>
<div class="panel"><div class="t"><span>Sample pack</span><span>Digital Trust</span></div><h3>Kraków dentists</h3>
<div class="big">58<small style="font-size:16px;color:#9DB5E8">/100</small></div>
<div class="rows"><div class="row"><div><div class="track"><i style="width:55%;background:#6FA8FF"></i></div>Website</div><b>55</b></div>
<div class="row"><div><div class="track"><i style="width:57%;background:#3DDC97"></i></div>Email</div><b>57</b></div>
<div class="row"><div><div class="track"><i style="width:63%;background:#B9A8FF"></i></div>Accessibility</div><b>63</b></div></div>
<div style="margin-top:12px;font-size:11.5px;color:#9DB5E8">20 prospects · snapshots · first emails</div></div></div></header>
<section id="what"><div class="eyebrow">How it works</div><h2>One scan, three audits</h2>
<p class="sub">Every prospect is checked with the same engines used in paid reports.</p>
<div class="cards"><div class="card"><div class="ic">1</div><h3>Website & AI</h3><p>104 checks: technical SEO, AI readiness, speed, security, content.</p></div>
<div class="card"><div class="ic">2</div><h3>Email trust</h3><p>SPF, DKIM, DMARC, MTA-STS, DNSSEC and public blacklists.</p></div>
<div class="card"><div class="ic">3</div><h3>Accessibility</h3><p>WCAG 2.2 structure, alt text, labels and the EAA statement.</p></div></div></section>
<section><div class="cta"><div><h2>Need 50 prospects, not 10?</h2><p>Prospect Pack 50 includes 50 scored businesses, snapshots and first emails. Delivered same day.</p></div>
<a class="btn" style="background:#fff;color:#0B1B33;border:0" href="mailto:hello@leadforge.example?subject=Prospect%20Pack">Order a pack</a></div></section>
<footer>LeadForge · public data only · business locations © OpenStreetMap contributors (ODbL) · scores are diagnostics, not guarantees.</footer>
</div>
<script>
const f=document.getElementById('f'),job=document.getElementById('job'),p=document.getElementById('p'),r=document.getElementById('r');
f.addEventListener('submit',async e=>{e.preventDefault();job.classList.add('show');p.textContent='Starting…';r.innerHTML='';
const body={place:document.getElementById('place').value.trim(),category:document.getElementById('cat').value,
limit:parseInt(document.getElementById('limit').value||'10'),with_access:document.getElementById('access').checked};
try{const x=await fetch('/api/scan',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
const j=await x.json();if(!x.ok)throw new Error(j.error||'failed');poll(j.id);}catch(err){p.textContent='Error: '+err.message;}});
async function poll(id){try{const x=await fetch('/api/status/'+id);const j=await x.json();p.textContent=(j.progress||j.status)+'\n'+(j.log||'');p.scrollTop=p.scrollHeight;
if(j.status==='done'){r.innerHTML='<a class="btn primary" href="'+j.report+'" target="_blank">Open leaderboard</a> '+(j.download?'<a class="btn" href="'+j.download+'">Download CSV</a>':'');return;}
if(j.status==='error'){p.textContent='Error: '+j.error;return;}setTimeout(()=>poll(id),1500);}catch(e){setTimeout(()=>poll(id),2500);}}
</script></body></html>"""


def _rate(ip: str, limit: int = 3, window: int = 3600) -> bool:
    now = time.time()
    with LOCK:
        hits = [t for t in RATE.get(ip, []) if now - t < window]
        if len(hits) >= limit:
            RATE[ip] = hits
            return False
        hits.append(now)
        RATE[ip] = hits
    return True


def _start(body: dict) -> dict:
    jid = uuid.uuid4().hex[:12]
    job = {"id": jid, "status": "queued", "progress": "Queued", "log": "", "report": "", "download": "", "error": ""}
    with LOCK:
        JOBS[jid] = job
    POOL.submit(_run, jid, body)
    return job


def _run(jid: str, body: dict) -> None:
    job = JOBS[jid]
    job.update(status="running", progress="Scanning…")

    def prog(msg: str) -> None:
        job["progress"] = msg
        job["log"] = (job.get("log", "") + msg + "\n")[-4000:]

    try:
        res = scan(
            str(body.get("place", "")).strip(),
            str(body.get("category", "dentist")),
            limit=max(1, min(25, int(body.get("limit", 10)))),
            out=OUT,
            with_access=bool(body.get("with_access", False)),
            workers=2,
            pdf=False,
            progress=prog,
        )
        job["dir"] = res["dir"]
        job.update(status="done", progress=f"Done — {len(res['prospects'])} prospects",
                   report=f"/files/job/{jid}/prospects.html",
                   download=f"/files/job/{jid}/prospects.csv",
                   count=len(res["prospects"]))
    except Exception as exc:
        job.update(status="error", error=str(exc)[:240], progress="Error")


class Handler(BaseHTTPRequestHandler):
    server_version = "LeadForge/0.1"

    def log_message(self, *a):
        if os.environ.get("LEADFORGE_VERBOSE"):
            super().log_message(*a)

    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(data)
        except BrokenPipeError:
            pass

    def _json(self, code, data):
        self._send(code, json.dumps(data), "application/json")

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path in ("/", "/index.html"):
            return self._send(200, landing_html())
        if path == "/health":
            return self._json(200, {"ok": True, "jobs": len(JOBS)})
        if path.startswith("/api/status/"):
            jid = path.rsplit("/", 1)[-1]
            job = JOBS.get(jid)
            if not job:
                return self._json(404, {"error": "unknown job"})
            return self._json(200, {k: job.get(k) for k in ("status", "progress", "log", "report", "download", "error", "count")})
        if path.startswith("/files/job/"):
            rest = urllib.parse.unquote(path[len("/files/job/"):])
            jid, _, rel = rest.partition("/")
            job = JOBS.get(jid)
            if not job or not job.get("dir"):
                return self._send(404, "Not found")
            return self._serve_file(rel, job["dir"])
        if path.startswith("/files/"):
            rel = urllib.parse.unquote(path[len("/files/"):])
            full = os.path.abspath(os.path.join(os.getcwd(), os.path.normpath(rel)))
            allowed = [os.path.abspath(OUT), os.path.abspath("samples")]
            if not any(full == a or full.startswith(a + os.sep) for a in allowed):
                return self._send(403, "Forbidden")
            return self._serve_file(rel, os.getcwd())
        return self._send(404, "Not found")

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path != "/api/scan":
            return self._json(404, {"error": "not found"})
        ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
        if not _rate(ip):
            return self._json(429, {"error": "Too many scans. Try again later."})
        length = int(self.headers.get("Content-Length") or 0)
        if length > 20_000:
            return self._json(413, {"error": "payload too large"})
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return self._json(400, {"error": "invalid json"})
        if not str(body.get("place", "")).strip():
            return self._json(400, {"error": "Enter a city or region"})
        return self._json(200, {"id": _start(body)["id"], "status": "queued"})

    def _serve_file(self, rel, root):
        safe = os.path.normpath(urllib.parse.unquote(rel)).lstrip(os.sep)
        full = os.path.abspath(os.path.join(os.path.abspath(root), safe))
        if not full.startswith(os.path.abspath(root) + os.sep) or not os.path.isfile(full):
            return self._send(404, "Not found")
        ctype = "text/html; charset=utf-8"
        for ext, t in ((".pdf", "application/pdf"), (".json", "application/json"), (".csv", "text/csv"),
                       (".png", "image/png"), (".svg", "image/svg+xml"), (".txt", "text/plain")):
            if full.endswith(ext):
                ctype = t
                break
        with open(full, "rb") as fh:
            self._send(200, fh.read(), ctype)


def serve(host="127.0.0.1", port=8093, out="leads"):
    global OUT
    OUT = out
    os.makedirs(out, exist_ok=True)
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"  LeadForge at http://{host}:{port}")
    print(f"  Scans write to: {os.path.abspath(out)}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
        httpd.server_close()
