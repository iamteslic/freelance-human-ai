"""Local web app for AccessCheck."""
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

from .service import audit_domain

JOBS: Dict[str, dict] = {}
RATE: Dict[str, List[float]] = {}
LOCK = threading.Lock()
POOL = ThreadPoolExecutor(max_workers=2)
OUT = "reports"
TOKEN = ""


def landing_html(samples: List[dict]) -> str:
    cards = ""
    for s in samples[:4]:
        cards += f"""<a class="sample" href="{html.escape(s['href'])}" target="_blank" rel="noopener">
        <div class="sd">{html.escape(s.get('domain',''))}</div><div class="ss">{html.escape(str(s.get('score','—')))}<small>/100</small></div>
        <div class="sm">{html.escape(s.get('grade',''))} · open →</div></a>"""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>AccessCheck — EAA & WCAG readiness</title>
<meta name="description" content="EAA/WCAG accessibility readiness review with a ready-to-publish accessibility statement and a WCAG-mapped fix pack.">
<style>
:root{{--a:#4338CA;--ink:#0B1B33;--line:#DDE3EC;--muted:#5A6B85;--bg:#F6F6FC}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.6}}
a{{color:inherit;text-decoration:none}} .wrap{{max-width:1080px;margin:0 auto;padding:0 24px}}
nav{{display:flex;justify-content:space-between;align-items:center;padding:18px 0}} .brand{{display:flex;gap:10px;align-items:center;font-weight:800;font-size:17px}}
.mark{{width:30px;height:30px;border-radius:9px;background:var(--a);color:#fff;display:grid;place-items:center;font-weight:800}}
.links{{display:flex;gap:20px;align-items:center;font-size:14px;color:var(--muted)}}
.btn{{border:1px solid var(--line);background:#fff;border-radius:9px;padding:10px 16px;font-weight:700;font-size:14px;cursor:pointer;display:inline-block}}
.btn.primary{{background:var(--a);border-color:var(--a);color:#fff}}
.hero{{padding:58px 0 38px}} .grid{{display:grid;grid-template-columns:1.1fr .9fr;gap:42px;align-items:center}}
.eyebrow{{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--a)}}
h1{{font-size:46px;line-height:1.07;letter-spacing:-.035em;margin:12px 0 14px}} .lede{{font-size:18px;color:#40536D;max-width:570px}}
form{{display:flex;gap:10px;margin-top:24px;max-width:540px}} input{{flex:1;padding:14px 16px;border:1px solid #CFD8E6;border-radius:10px;font-size:15px;outline:none}}
input:focus{{border-color:var(--a);box-shadow:0 0 0 4px rgba(67,56,202,.12)}} .note{{font-size:12.5px;color:var(--muted);margin-top:10px}}
.panel{{background:linear-gradient(160deg,#0B1B33,#26235C 60%,var(--a));border-radius:20px;padding:26px;color:#fff;box-shadow:0 30px 60px -30px rgba(11,27,51,.5)}}
.panel .t{{display:flex;justify-content:space-between;font-size:11px;color:#B9B7FF;text-transform:uppercase;letter-spacing:.08em}}
.panel h3{{margin:12px 0 2px}} .big{{font-size:62px;font-weight:800;letter-spacing:-.05em}} .big small{{font-size:16px;color:#B9B7FF}}
.bar{{height:8px;background:#2E2A66;border-radius:99px;overflow:hidden;margin:5px 0}} .bar i{{display:block;height:8px;background:#8B85FF}}
.job{{display:none;margin-top:14px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px}} .job.show{{display:block}}
section{{padding:48px 0}} h2{{font-size:31px;letter-spacing:-.03em;margin:0 0 6px}} .sub{{color:var(--muted);max-width:640px;margin-bottom:20px}}
.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}} .card{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}}
.card h3{{font-size:16px;margin:0 0 6px}} .card p{{font-size:13.5px;color:#4A5D76;margin:0}}
.ic{{width:32px;height:32px;border-radius:9px;background:#EEEDFF;color:var(--a);display:grid;place-items:center;font-weight:800;margin-bottom:10px}}
.samples{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}} .sample{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px}}
.sd{{font-size:13px;color:var(--muted)}} .ss{{font-size:34px;font-weight:800;letter-spacing:-.03em;margin-top:8px}} .ss small{{font-size:13px;color:var(--muted);margin-left:4px}} .sm{{font-size:12px;color:var(--muted)}}
.pricing{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}} .price{{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px;display:flex;flex-direction:column}}
.price.hot{{border-color:var(--a);box-shadow:0 20px 40px -28px rgba(67,56,202,.6)}} .tag{{font-size:11px;font-weight:800;color:var(--a);text-transform:uppercase;letter-spacing:.1em}}
.amount{{font-size:40px;font-weight:800;letter-spacing:-.04em;margin:6px 0}} .amount small{{font-size:13px;color:var(--muted)}}
.price ul{{list-style:none;padding:0;margin:12px 0 18px;font-size:13px;color:#42556E;display:flex;flex-direction:column;gap:7px;flex:1}}
.price li::before{{content:"✓";color:var(--a);font-weight:800;margin-right:7px}}
.cta{{background:linear-gradient(135deg,#0B1B33,var(--a));color:#fff;border-radius:18px;padding:34px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.cta h2{{color:#fff}} .cta p{{color:#D9D7FF;margin:0;max-width:600px}}
footer{{border-top:1px solid var(--line);padding:24px 0 44px;color:var(--muted);font-size:12px}}
@media(max-width:900px){{.grid,.cards,.pricing,.samples{{grid-template-columns:1fr}} h1{{font-size:34px}} .cta{{flex-direction:column;align-items:flex-start}}}}
</style></head><body><div class="wrap">
<nav><a class="brand" href="/"><span class="mark">A</span>AccessCheck</a><div class="links">
<a href="#what">What we check</a><a href="#samples">Samples</a><a href="#pricing">Pricing</a>
<a class="btn primary" href="mailto:hello@accesscheck.example">Book a call</a></div></nav>
<header class="hero"><div class="grid"><div><div class="eyebrow">EAA readiness · WCAG 2.2</div>
<h1>Is your website ready for the European Accessibility Act?</h1>
<p class="lede">The EAA applies since June 2025. Get a readiness score, a WCAG-mapped fix list and a ready-to-edit accessibility statement — in minutes.</p>
<form id="f"><input id="u" placeholder="https://yourcompany.com" aria-label="Website URL" required><button class="btn primary">Run free check</button></form>
<div class="note">Public pages only · no login · report stays on this instance</div>
<div class="job" id="job"><b>Checking…</b><div id="p" style="color:var(--muted);font-size:13px;margin:4px 0 8px">Starting</div><div id="r"></div></div></div>
<div class="panel"><div class="t"><span>Live example</span><span>AccessCheck</span></div><h3>acme-shop.com</h3>
<div class="big">62<small style="margin-left:8px;vertical-align:12px">/100</small></div>
<div class="bar"><i style="width:28%"></i></div><div class="t"><span>Statement</span><span>missing</span></div>
<div class="bar"><i style="width:55%"></i></div><div class="t"><span>Structure</span><span>55</span></div>
<div class="bar"><i style="width:63%"></i></div><div class="t"><span>Perceivable</span><span>63</span></div>
</div></div></header>
<section id="what"><div class="eyebrow">What we check</div><h2>A readiness review, not a checkbox</h2>
<p class="sub">Static review of the public HTML, mapped to WCAG 2.2 criteria. We tell you what is missing, why it matters and what to change.</p>
<div class="cards">
<div class="card"><div class="ic">1</div><h3>Accessibility statement</h3><p>Exists, conformance level, review date, known gaps, contact and redress.</p></div>
<div class="card"><div class="ic">2</div><h3>Structure</h3><p>Headings, landmarks, link text, skip link, tables, focus order and language.</p></div>
<div class="card"><div class="ic">3</div><h3>Perceivable content</h3><p>Alt text, form labels, iframe titles, zoom and autocomplete.</p></div>
<div class="card"><div class="ic">4</div><h3>Feedback</h3><p>A visible route to report a barrier and request an alternative format.</p></div>
<div class="card"><div class="ic">5</div><h3>Statement generator</h3><p>A public statement template pre-filled with your detected gaps.</p></div>
<div class="card"><div class="ic">6</div><h3>WCAG roadmap</h3><p>Every finding mapped to a criterion, with impact, effort and a concrete fix.</p></div>
</div></section>
<section id="samples"><div class="eyebrow">Proof</div><h2>Sample reviews</h2><p class="sub">Real reports generated by this engine.</p>
<div class="samples">{cards}</div></section>
<section id="pricing"><div class="eyebrow">Pricing</div><h2>Start with one review</h2>
<div class="pricing">
<div class="price"><div class="tag">Statement</div><div class="amount">$99<small> one-off</small></div><ul><li>Ready-to-edit statement</li><li>Detected gaps</li><li>Contact/redress wording</li></ul><a class="btn" href="mailto:hello@accesscheck.example?subject=Statement">Order</a></div>
<div class="price hot"><div class="tag">Readiness</div><div class="amount">$199<small> one-off</small></div><ul><li>Full PDF review</li><li>WCAG roadmap</li><li>Statement template</li><li>30-day re-check</li></ul><a class="btn primary" href="mailto:hello@accesscheck.example?subject=Readiness">Order</a></div>
<div class="price"><div class="tag">Monitor</div><div class="amount">$99<small>/month</small></div><ul><li>Monthly re-review</li><li>Statement date updates</li><li>Progress report</li></ul><a class="btn" href="mailto:hello@accesscheck.example?subject=Monitoring">Start</a></div>
</div></section>
<section><div class="cta"><div><h2>Want the statement and fixes implemented?</h2><p>We publish the statement, fix the priority WCAG issues and re-run the review to prove the improvement.</p></div><a class="btn" style="background:#fff;color:#0B1B33;border:0" href="mailto:hello@accesscheck.example">Book a call</a></div></section>
<footer><b>AccessCheck</b> · EAA readiness · hello@accesscheck.example<br>Static readiness review — not a certification or legal advice.</footer>
</div>
<script>
const f=document.getElementById('f'),job=document.getElementById('job'),p=document.getElementById('p'),r=document.getElementById('r');
f.addEventListener('submit',async e=>{{e.preventDefault();const u=document.getElementById('u').value.trim();if(!u)return;
job.classList.add('show');p.textContent='Starting…';r.innerHTML='';
try{{const x=await fetch('/api/audit',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{url:u}})}});const j=await x.json();if(!x.ok)throw new Error(j.error||'failed');poll(j.id);}}catch(err){{p.textContent='Error: '+err.message;}}}});
async function poll(id){{try{{const x=await fetch('/api/status/'+id);const j=await x.json();p.textContent=j.progress||j.status;
if(j.status==='done'){{r.innerHTML='<a class="btn primary" href="'+j.report+'" target="_blank">Open report</a> '+(j.pdf?'<a class="btn" href="'+j.pdf+'" target="_blank">PDF</a>':'');return;}}
if(j.status==='error'){{p.textContent='Error: '+j.error;return;}}setTimeout(()=>poll(id),1400);}}catch(e){{setTimeout(()=>poll(id),2200);}}}}
</script></body></html>"""


def _samples() -> List[dict]:
    out = []
    if not os.path.isdir("samples"):
        return out
    for name in sorted(os.listdir("samples")):
        d = os.path.join("samples", name)
        if not os.path.isfile(os.path.join(d, "report.html")):
            continue
        score = grade = domain = ""
        j = os.path.join(d, "report.json")
        if os.path.exists(j):
            try:
                data = json.load(open(j, encoding="utf-8"))
                score, grade, domain = data.get("overall"), data.get("grade"), data.get("domain")
            except Exception:
                pass
        out.append({"domain": domain or name, "score": score, "grade": grade,
                    "href": f"/files/{d}/report.html"})
    return out


def _rate(ip: str, limit: int = 8, window: int = 3600) -> bool:
    now = time.time()
    with LOCK:
        hits = [t for t in RATE.get(ip, []) if now - t < window]
        if len(hits) >= limit:
            RATE[ip] = hits
            return False
        hits.append(now)
        RATE[ip] = hits
    return True


def _start(url: str) -> dict:
    jid = uuid.uuid4().hex[:12]
    job = {"id": jid, "status": "queued", "progress": "Queued", "url": url,
           "report": "", "pdf": "", "error": ""}
    with LOCK:
        JOBS[jid] = job
    POOL.submit(_run, jid, url)
    return job


def _run(jid: str, url: str) -> None:
    job = JOBS[jid]
    job.update(status="running", progress="Crawling…")
    try:
        report, paths = audit_domain(url, out=os.path.join(OUT, "jobs", jid), pdf=True,
                                     progress=lambda m: job.update(progress=m))
        job.update(status="done", progress=f"Done — {report.overall:.0f}/100 ({report.grade})",
                   score=report.overall, grade=report.grade, report=f"/report/{jid}",
                   pdf=f"/report/{jid}.pdf", html_path=paths.get("html", ""),
                   pdf_path=paths.get("pdf", ""))
    except Exception as exc:
        job.update(status="error", error=str(exc)[:200], progress="Error")


class Handler(BaseHTTPRequestHandler):
    server_version = "AccessCheck/0.1"

    def log_message(self, *a):
        if os.environ.get("ACCESSCHECK_VERBOSE"):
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
            return self._send(200, landing_html(_samples()))
        if path == "/health":
            return self._json(200, {"ok": True, "jobs": len(JOBS)})
        if path.startswith("/api/status/"):
            jid = path.rsplit("/", 1)[-1]
            job = JOBS.get(jid)
            if not job:
                return self._json(404, {"error": "unknown job"})
            return self._json(200, {k: job.get(k) for k in ("status", "progress", "report", "pdf", "error", "score", "grade")})
        if path.startswith("/report/"):
            return self._serve_report(path)
        if path.startswith("/files/"):
            rel = urllib.parse.unquote(path[len("/files/"):])
            full = os.path.abspath(os.path.join(os.getcwd(), os.path.normpath(rel)))
            allowed = [os.path.abspath(OUT), os.path.abspath("samples")]
            if not any(full == a or full.startswith(a + os.sep) for a in allowed):
                return self._send(403, "Forbidden")
            return self._serve_file(rel, os.getcwd())
        return self._send(404, "Not found")

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path != "/api/audit":
            return self._json(404, {"error": "not found"})
        ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
        if not _rate(ip):
            return self._json(429, {"error": "Too many checks. Try again later."})
        length = int(self.headers.get("Content-Length") or 0)
        if length > 50_000:
            return self._json(413, {"error": "payload too large"})
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            url = str(data.get("url", "")).strip()
            if TOKEN and data.get("token") != TOKEN:
                return self._json(401, {"error": "invalid token"})
        except Exception:
            return self._json(400, {"error": "invalid request"})
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        return self._json(200, {"id": _start(url)["id"], "status": "queued"})

    def _serve_report(self, path):
        jid = path[len("/report/"):]
        kind = "html"
        if jid.endswith(".pdf"):
            jid, kind = jid[:-4], "pdf"
        job = JOBS.get(jid)
        if not job or job.get("status") != "done":
            return self._send(404, "<h1>Report not ready</h1>")
        target = job.get("html_path") if kind == "html" else job.get("pdf_path")
        if not target or not os.path.isfile(target):
            return self._send(404, "<h1>File not available</h1>")
        with open(target, "rb") as fh:
            body = fh.read()
        self._send(200, body, "application/pdf" if kind == "pdf" else "text/html; charset=utf-8",
                   {"Cache-Control": "no-store"})

    def _serve_file(self, rel, root):
        safe = os.path.normpath(urllib.parse.unquote(rel)).lstrip(os.sep)
        full = os.path.abspath(os.path.join(os.path.abspath(root), safe))
        if not full.startswith(os.path.abspath(root) + os.sep) or not os.path.isfile(full):
            return self._send(404, "Not found")
        ctype = "text/html; charset=utf-8"
        for ext, t in ((".pdf", "application/pdf"), (".json", "application/json"),
                       (".png", "image/png"), (".svg", "image/svg+xml"), (".csv", "text/csv")):
            if full.endswith(ext):
                ctype = t
                break
        with open(full, "rb") as fh:
            self._send(200, fh.read(), ctype)


def serve(host="127.0.0.1", port=8092, out="reports", token=""):
    global OUT, TOKEN
    OUT = out
    TOKEN = token or os.environ.get("ACCESSCHECK_TOKEN", "")
    os.makedirs(out, exist_ok=True)
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"  AccessCheck at http://{host}:{port}")
    print(f"  Reports: {os.path.abspath(out)}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
        httpd.server_close()
