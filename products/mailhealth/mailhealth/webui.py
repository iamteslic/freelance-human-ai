"""Local web app for MailHealth: landing page, audit jobs, report delivery."""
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
from typing import Dict, List, Optional

from .brand import BRAND
from .dns import normalise_domain, valid_domain
from .report import fixpack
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
        <div class="sd">{html.escape(s.get('domain',''))}</div>
        <div class="ss">{html.escape(str(s.get('score','—')))}<small>/100</small></div>
        <div class="sm">{html.escape(s.get('grade',''))} · open report →</div></a>"""
    if not cards:
        cards = '<p class="muted">Samples appear after the first audit.</p>'
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{BRAND.name} — email deliverability & domain trust audit</title>
<meta name="description" content="Find out if your domain can be spoofed and whether your invoices reach the inbox. SPF, DKIM, DMARC, MTA-STS, DNSSEC and blacklist audit with exact DNS fixes.">
<style>
:root{{--accent:#0F766E;--ink:#0B1B33;--line:#DDE3EC;--muted:#5A6B85;--bg:#F4F8F7}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.6}}
a{{color:inherit;text-decoration:none}} .wrap{{max-width:1080px;margin:0 auto;padding:0 24px}}
nav{{display:flex;justify-content:space-between;align-items:center;padding:18px 0}}
.brand{{display:flex;gap:10px;align-items:center;font-weight:800;font-size:17px}}
.mark{{width:30px;height:30px;border-radius:9px;background:var(--accent);color:#fff;display:grid;place-items:center;font-weight:800}}
.links{{display:flex;gap:20px;align-items:center;font-size:14px;color:var(--muted)}}
.btn{{display:inline-block;border:1px solid var(--line);background:#fff;border-radius:9px;padding:10px 16px;font-weight:700;font-size:14px;cursor:pointer}}
.btn.primary{{background:var(--accent);border-color:var(--accent);color:#fff}}
.hero{{padding:60px 0 40px}} .grid{{display:grid;grid-template-columns:1.1fr .9fr;gap:44px;align-items:center}}
.eyebrow{{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}}
h1{{font-size:44px;line-height:1.07;letter-spacing:-.035em;margin:12px 0 14px;max-width:600px}}
.lede{{font-size:18px;color:#40536D;max-width:560px}}
form{{display:flex;gap:10px;margin-top:24px;max-width:540px}}
input{{flex:1;padding:14px 16px;border:1px solid #CFD8E6;border-radius:10px;font-size:15px;outline:none}}
input:focus{{border-color:var(--accent);box-shadow:0 0 0 4px rgba(15,118,110,.12)}}
.note{{font-size:12.5px;color:var(--muted);margin-top:10px}}
.panel{{background:linear-gradient(160deg,var(--ink),#123B4A 60%,var(--accent));border-radius:20px;padding:26px;color:#fff;box-shadow:0 30px 60px -30px rgba(11,27,51,.5)}}
.panel .top{{display:flex;justify-content:space-between;font-size:11px;color:#9FD8D2;letter-spacing:.08em;text-transform:uppercase}}
.panel h3{{margin:12px 0 2px;font-size:20px}} .big{{font-size:64px;font-weight:800;letter-spacing:-.05em;line-height:1}}
.rows{{margin-top:14px;display:flex;flex-direction:column;gap:8px}} .row{{display:grid;grid-template-columns:1fr 42px;gap:10px;font-size:12.5px}}
.track{{height:8px;background:#20395F;border-radius:99px;overflow:hidden}} .track i{{display:block;height:8px}}
.job{{display:none;margin-top:14px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px}} .job.show{{display:block}}
section{{padding:50px 0}} h2{{font-size:32px;letter-spacing:-.03em;margin:0 0 6px}}
.sub{{color:var(--muted);max-width:620px;margin-bottom:22px}}
.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}}
.card h3{{font-size:16px;margin:0 0 6px}} .card p{{font-size:13.5px;color:#4A5D76;margin:0}}
.icon{{width:32px;height:32px;border-radius:9px;background:#E6F4F1;color:var(--accent);display:grid;place-items:center;font-weight:800;margin-bottom:10px}}
.samples{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.sample{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px}}
.sd{{font-size:13px;color:var(--muted)}} .ss{{font-size:34px;font-weight:800;letter-spacing:-.03em;margin-top:8px}}
.ss small{{font-size:13px;color:var(--muted);margin-left:4px}} .sm{{font-size:12px;color:var(--muted)}}
.pricing{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.price{{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px;display:flex;flex-direction:column}}
.price.hot{{border-color:var(--accent);box-shadow:0 20px 40px -28px rgba(15,118,110,.6)}}
.price .tag{{font-size:11px;font-weight:800;color:var(--accent);text-transform:uppercase;letter-spacing:.1em}}
.price .amount{{font-size:40px;font-weight:800;letter-spacing:-.04em;margin:6px 0}} .price .amount small{{font-size:13px;color:var(--muted)}}
.price ul{{list-style:none;padding:0;margin:12px 0 18px;font-size:13px;color:#42556E;display:flex;flex-direction:column;gap:7px;flex:1}}
.price li::before{{content:"✓";color:var(--accent);font-weight:800;margin-right:7px}}
.faq{{display:grid;grid-template-columns:1fr 1fr;gap:14px}} .faq div{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}}
.faq b{{display:block;margin-bottom:4px}} .faq p{{margin:0;font-size:13px;color:#4A5D76}}
footer{{border-top:1px solid var(--line);padding:24px 0 44px;color:var(--muted);font-size:12px}}
.cta{{background:linear-gradient(135deg,var(--ink),var(--accent));color:#fff;border-radius:18px;padding:34px;display:flex;justify-content:space-between;gap:20px;align-items:center}}
.cta h2{{color:#fff}} .cta p{{color:#D7F0ED;margin:0;max-width:560px}}
@media(max-width:900px){{.grid,.cards,.pricing,.faq,.samples{{grid-template-columns:1fr}} h1{{font-size:36px}} .cta{{flex-direction:column;align-items:flex-start}}}}
</style></head><body><div class="wrap">
<nav><a class="brand" href="/"><span class="mark">{BRAND.name[0]}</span>{BRAND.name}</a>
<div class="links"><a href="#what">What we check</a><a href="#samples">Samples</a><a href="#pricing">Pricing</a>
<a class="btn primary" href="mailto:{BRAND.email}">Book a call</a></div></nav>

<header class="hero"><div class="grid"><div>
<div class="eyebrow">Email deliverability & domain trust</div>
<h1>Can your domain be trusted with business email?</h1>
<p class="lede">If SPF, DKIM or DMARC is missing, anyone can send invoices as your brand — and your
own mail may land in spam. Get a clear score, the exact DNS records, and a report you can forward.</p>
<form id="f"><input id="d" name="domain" placeholder="yourcompany.com" aria-label="Domain" required>
<button class="btn primary" type="submit">Run free check</button></form>
<div class="note">No signup · Public DNS only · Reports stay on this instance</div>
<div class="job" id="job"><b>Checking…</b><div id="p" style="color:var(--muted);font-size:13px;margin:4px 0 8px">Starting</div><div id="r"></div></div>
</div>
<div class="panel"><div class="top"><span>Live example</span><span>MailHealth</span></div>
<h3>acme-dental.com</h3><div class="big">57<small style="font-size:17px;color:#9FD8D2;margin-left:8px;vertical-align:11px">/100</small></div>
<div class="rows">
<div class="row"><div><div class="track"><i style="width:95%;background:#3DDC97"></i></div><span>Authentication</span></div><b>95</b></div>
<div class="row"><div><div class="track"><i style="width:42%;background:#FFC65C"></i></div><span>Enforcement</span></div><b>42</b></div>
<div class="row"><div><div class="track"><i style="width:68%;background:#FFC65C"></i></div><span>Infrastructure</span></div><b>68</b></div>
<div class="row"><div><div class="track"><i style="width:74%;background:#6FA8FF"></i></div><span>Reputation</span></div><b>74</b></div>
</div></div></div></header>

<section id="what"><div class="eyebrow">What we check</div><h2>Four layers of email trust</h2>
<p class="sub">Everything is measured from public DNS. No mailbox access, no SMTP probing, no paid APIs.</p>
<div class="cards">
<div class="card"><div class="icon">1</div><h3>Authentication</h3><p>SPF syntax and lookup budget, DKIM selectors and key strength, DMARC presence and reporting.</p></div>
<div class="card"><div class="icon">2</div><h3>Enforcement</h3><p>DMARC policy, percentage, alignment and subdomain coverage — the difference between monitoring and blocking spoofing.</p></div>
<div class="card"><div class="icon">3</div><h3>Infrastructure</h3><p>MX, MTA-STS, TLS-RPT and DNSSEC. The plumbing that keeps inbound mail encrypted and DNS trustworthy.</p></div>
<div class="card"><div class="icon">4</div><h3>Reputation</h3><p>Public blacklists across mail hosts and domain IPs, BIMI readiness and domain age.</p></div>
<div class="card"><div class="icon">5</div><h3>Exact fixes</h3><p>Copy-paste DNS records for SPF, DKIM, DMARC, MTA-STS, TLS-RPT and BIMI, plus a deployment order.</p></div>
<div class="card"><div class="icon">6</div><h3>Recurring checks</h3><p>Re-run monthly, compare scores, and send a progress report showing spoofing protection and remaining gaps.</p></div>
</div></section>

<section id="samples"><div class="eyebrow">Proof</div><h2>Sample reports</h2><p class="sub">Real audits generated by this engine.</p>
<div class="samples">{cards}</div></section>

<section id="pricing"><div class="eyebrow">Pricing</div><h2>Start with one domain</h2>
<p class="sub">Prices are what agencies charge for the same deliverable. No subscription required to try.</p>
<div class="pricing">
<div class="price"><div class="tag">Starter</div><div class="amount">$49<small> one-off</small></div>
<ul><li>1 domain, full PDF</li><li>SPF/DKIM/DMARC checks</li><li>Blacklist scan</li><li>DNS fix pack</li></ul>
<a class="btn" href="mailto:{BRAND.email}?subject=Starter%20check">Order starter</a></div>
<div class="price hot"><div class="tag">Pro</div><div class="amount">$99<small> one-off</small></div>
<ul><li>Everything in Starter</li><li>MTA-STS, TLS-RPT, DNSSEC</li><li>30-min walkthrough</li><li>Re-check after fixes</li></ul>
<a class="btn primary" href="mailto:{BRAND.email}?subject=Pro%20check">Order pro</a></div>
<div class="price"><div class="tag">Monitoring</div><div class="amount">$29<small>/month</small></div>
<ul><li>Monthly re-check</li><li>Score history + alerts</li><li>White-label report</li><li>Cancel anytime</li></ul>
<a class="btn" href="mailto:{BRAND.email}?subject=Monitoring">Start monitoring</a></div>
</div></section>

<section><div class="cta"><div><h2>Want the records deployed for you?</h2>
<p>We publish SPF, DKIM, DMARC, MTA-STS and TLS-RPT, verify propagation, and re-run the audit to prove it.</p></div>
<a class="btn" style="background:#fff;color:#0B1B33;border:0" href="mailto:{BRAND.email}">Book a call</a></div></section>

<section><div class="eyebrow">FAQ</div><h2>Questions, answered</h2>
<div class="faq" style="margin-top:18px">
<div><b>Do you need access to my mailbox?</b><p>No. Everything is public DNS. We never log in, send test mail, or read messages.</p></div>
<div><b>Can you guarantee inbox placement?</b><p>No. We measure authentication, policy and public reputation. Inbox placement also depends on content and sending history.</p></div>
<div><b>We use Google/Microsoft — are we already fine?</b><p>Usually the provider publishes DKIM, but SPF, DMARC enforcement, DNSSEC and subdomain policy are still your responsibility.</p></div>
<div><b>How long does it take?</b><p>About 10–20 seconds for DNS, plus a few seconds for the PDF.</p></div>
</div></section>

<footer><b>{BRAND.name}</b> · Email deliverability & domain trust · {BRAND.email}<br>
Diagnostic based on public DNS, not a guarantee of inbox placement.</footer>
</div>
<script>
const f=document.getElementById('f'),job=document.getElementById('job'),p=document.getElementById('p'),r=document.getElementById('r');
f.addEventListener('submit',async e=>{{e.preventDefault();const d=document.getElementById('d').value.trim();if(!d)return;
job.classList.add('show');p.textContent='Starting…';r.innerHTML='';
try{{const x=await fetch('/api/audit',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{domain:d}})}});const j=await x.json();if(!x.ok)throw new Error(j.error||'failed');poll(j.id);}}catch(err){{p.textContent='Error: '+err.message;}}}});
async function poll(id){{try{{const x=await fetch('/api/status/'+id);const j=await x.json();p.textContent=j.progress||j.status;
if(j.status==='done'){{r.innerHTML='<a class="btn primary" href="'+j.report+'" target="_blank">Open report</a> '+(j.pdf?'<a class="btn" href="'+j.pdf+'" target="_blank">PDF</a>':'');return;}}
if(j.status==='error'){{p.textContent='Error: '+j.error;return;}}setTimeout(()=>poll(id),1200);}}catch(e){{setTimeout(()=>poll(id),2000);}}}}
</script></body></html>"""


def _load_samples() -> List[dict]:
    out = []
    root = "samples"
    if not os.path.isdir(root):
        return out
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        h = os.path.join(d, "report.html")
        if not os.path.isfile(h):
            continue
        score = grade = domain = ""
        j = os.path.join(d, "report.json")
        if os.path.exists(j):
            try:
                data = json.load(open(j, encoding="utf-8"))
                score = data.get("overall")
                grade = data.get("grade")
                domain = data.get("domain")
            except Exception:
                pass
        out.append({"domain": domain or name, "score": score, "grade": grade,
                    "href": f"/files/{d}/report.html"})
    return out


def _rate_ok(ip: str, limit: int = 8, window: int = 3600) -> bool:
    now = time.time()
    with LOCK:
        hits = [t for t in RATE.get(ip, []) if now - t < window]
        if len(hits) >= limit:
            RATE[ip] = hits
            return False
        hits.append(now)
        RATE[ip] = hits
    return True


def start_job(domain: str) -> dict:
    jid = uuid.uuid4().hex[:12]
    job = {"id": jid, "status": "queued", "progress": "Queued", "domain": domain,
           "report": "", "pdf": "", "error": ""}
    with LOCK:
        JOBS[jid] = job
    POOL.submit(_run_job, jid, domain)
    return job


def _run_job(jid: str, domain: str) -> None:
    job = JOBS[jid]
    job.update(status="running", progress="Collecting DNS…")
    try:
        report, paths = audit_domain(domain, out=os.path.join(OUT, "jobs", jid), pdf=True,
                                     progress=lambda m: job.update(progress=m))
        job.update(status="done", progress=f"Done — {report.overall:.0f}/100 ({report.grade})",
                   score=report.overall, grade=report.grade,
                   report=f"/report/{jid}", pdf=f"/report/{jid}.pdf",
                   html_path=paths.get("html", ""), pdf_path=paths.get("pdf", ""))
    except Exception as exc:
        job.update(status="error", error=str(exc)[:200], progress="Error")


class Handler(BaseHTTPRequestHandler):
    server_version = "MailHealth/0.1"

    def log_message(self, *a):
        if os.environ.get("MAILHEALTH_VERBOSE"):
            super().log_message(*a)

    def _send(self, code, body: bytes, ctype="text/html; charset=utf-8", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def _json(self, code, data):
        self._send(code, json.dumps(data).encode(), "application/json")

    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path in ("/", "/index.html"):
            return self._send(200, landing_html(_load_samples()).encode())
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
                return self._send(403, b"Forbidden")
            return self._serve_file(rel, os.getcwd())
        return self._send(404, b"<h1>Not found</h1>")

    def do_POST(self):
        if urllib.parse.urlsplit(self.path).path != "/api/audit":
            return self._json(404, {"error": "not found"})
        ip = self.headers.get("X-Forwarded-For", self.client_address[0]).split(",")[0].strip()
        if not _rate_ok(ip):
            return self._json(429, {"error": "Too many checks. Try again later."})
        length = int(self.headers.get("Content-Length") or 0)
        if length > 50_000:
            return self._json(413, {"error": "payload too large"})
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            domain = normalise_domain(str(data.get("domain", "")))
            if TOKEN and data.get("token") != TOKEN:
                return self._json(401, {"error": "invalid token"})
        except Exception:
            return self._json(400, {"error": "invalid request"})
        if not valid_domain(domain):
            return self._json(400, {"error": "Enter a valid domain, e.g. yourcompany.com"})
        job = start_job(domain)
        return self._json(200, {"id": job["id"], "status": job["status"]})

    def _serve_report(self, path):
        jid = path[len("/report/"):]
        kind = "html"
        if jid.endswith(".pdf"):
            jid, kind = jid[:-4], "pdf"
        job = JOBS.get(jid)
        if not job or job.get("status") != "done":
            return self._send(404, b"<h1>Report not ready</h1>")
        target = job.get("html_path") if kind == "html" else job.get("pdf_path")
        if not target or not os.path.isfile(target):
            return self._send(404, b"<h1>File not available</h1>")
        with open(target, "rb") as fh:
            body = fh.read()
        self._send(200, body, "application/pdf" if kind == "pdf" else "text/html; charset=utf-8",
                   {"Cache-Control": "no-store"})

    def _serve_file(self, rel, root):
        safe = os.path.normpath(urllib.parse.unquote(rel)).lstrip(os.sep)
        full = os.path.abspath(os.path.join(os.path.abspath(root), safe))
        if not full.startswith(os.path.abspath(root) + os.sep):
            return self._send(403, b"Forbidden")
        if not os.path.isfile(full):
            return self._send(404, b"<h1>Not found</h1>")
        ctype = "text/html; charset=utf-8"
        for ext, t in ((".pdf", "application/pdf"), (".json", "application/json"),
                       (".png", "image/png"), (".svg", "image/svg+xml"), (".txt", "text/plain")):
            if full.endswith(ext):
                ctype = t
                break
        with open(full, "rb") as fh:
            self._send(200, fh.read(), ctype)


def serve(host="127.0.0.1", port=8090, out="reports", token="") -> None:
    global OUT, TOKEN
    OUT = out
    TOKEN = token or os.environ.get("MAILHEALTH_TOKEN", "")
    os.makedirs(out, exist_ok=True)
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"  MailHealth at http://{host}:{port}")
    print(f"  Reports: {os.path.abspath(out)}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
        httpd.server_close()
