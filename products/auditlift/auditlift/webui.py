"""Local web app: landing page, audit jobs and report delivery."""
from __future__ import annotations

import html
import ipaddress
import json
import os
import re
import socket
import threading
import time
import urllib.parse
import uuid
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Dict, List, Optional

from .config import AuditOptions, Brand
from .engine import audit, slug
from .net import ensure_scheme

JOBS: Dict[str, dict] = {}
RATE: Dict[str, List[float]] = {}
LOCK = threading.Lock()
POOL = ThreadPoolExecutor(max_workers=2)
SAMPLES: List[dict] = []
JOBS_FILE = ""
OUT_DIR = "reports"
BRAND = Brand()
TOKEN = ""


# --------------------------------------------------------------------- landing
def landing_html(brand: Brand, samples: List[dict], endpoint: str = "/api/audit", static: bool = False) -> str:
    accent = brand.color
    ink = brand.ink
    sample_cards = ""
    for s in samples[:6]:
        sample_cards += f"""
        <a class="sample" href="{html.escape(s['href'])}" target="_blank" rel="noopener">
          <div class="sample-top"><span class="dot"></span><span>{html.escape(s.get('domain',''))}</span></div>
          <div class="sample-score">{html.escape(str(s.get('score','—')))}<small>/100</small></div>
          <div class="sample-meta">{html.escape(s.get('grade',''))} · {html.escape(s.get('date',''))}</div>
          <div class="sample-link">Open sample report →</div>
        </a>"""
    if not sample_cards:
        sample_cards = '<p class="muted">Sample reports will appear here after the first audit.</p>'

    form_action = endpoint if not static else (brand.email and f"mailto:{brand.email}")
    preview_link = (samples[0]["href"].replace("report.html", "report.pdf")
                    if samples else "mailto:" + brand.email)
    js = """
<script>
const form = document.getElementById('audit-form');
const box = document.getElementById('job');
const input = document.getElementById('url');
const btn = document.getElementById('run');
function setProgress(t){ document.getElementById('progress').textContent = t; }
form.addEventListener('submit', async (e) => {
  if (STATIC) return;
  e.preventDefault();
  const url = input.value.trim();
  if(!url) return;
  btn.disabled = true; box.classList.add('show'); setProgress('Starting audit…');
  try {
    const r = await fetch(ENDPOINT, {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({url})});
    const data = await r.json();
    if(!r.ok) throw new Error(data.error || 'Could not start');
    poll(data.id);
  } catch(err) {
    setProgress('Error: ' + err.message); btn.disabled = false;
  }
});
async function poll(id){
  try {
    const r = await fetch('/api/status/' + id);
    const d = await r.json();
    setProgress(d.progress || d.status);
    if(d.status === 'done'){
      document.getElementById('result').innerHTML =
        '<a class="btn primary" href="' + d.report + '" target="_blank" rel="noopener">Open your report</a> ' +
        (d.pdf ? '<a class="btn" href="' + d.pdf + '" target="_blank" rel="noopener">Download PDF</a>' : '');
      btn.disabled = false; return;
    }
    if(d.status === 'error'){ setProgress('Error: ' + d.error); btn.disabled = false; return; }
    setTimeout(() => poll(id), 1500);
  } catch(e){ setTimeout(() => poll(id), 2500); }
}
</script>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(brand.name)} — {html.escape(brand.tagline)}</title>
<meta name="description" content="A 100-point website audit covering search, AI-readiness, speed, security, accessibility, content and privacy. Client-ready PDF in minutes.">
<meta property="og:type" content="website">
<meta property="og:title" content="{html.escape(brand.name)} — {html.escape(brand.tagline)}">
<meta property="og:description" content="Find out why AI assistants ignore your website. 100+ checks, client-ready PDF, copy-paste fixes.">
<meta property="og:url" content="{html.escape(brand.website)}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "ProfessionalService", "name": brand.name, "url": brand.website, "email": brand.email, "description": "Website health and AI-readiness audits with a client-ready report and fix pack.", "areaServed": "Worldwide"})}</script>
<style>
:root{{--accent:{accent};--ink:{ink};--line:#E4E9F1;--muted:#63748C;--bg:#F6F8FC}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;line-height:1.6}}
a{{color:inherit;text-decoration:none}}
.wrap{{max-width:1100px;margin:0 auto;padding:0 24px}}
nav{{display:flex;justify-content:space-between;align-items:center;padding:18px 0}}
.brand{{display:flex;align-items:center;gap:10px;font-weight:800;font-size:17px}}
.mark{{width:30px;height:30px;border-radius:9px;background:var(--accent);color:#fff;display:grid;place-items:center;font-weight:800}}
.navlinks{{display:flex;gap:22px;align-items:center;font-size:14px;color:var(--muted)}}
.btn{{display:inline-block;border:1px solid var(--line);background:#fff;color:var(--ink);padding:10px 16px;border-radius:9px;font-weight:700;font-size:14px;cursor:pointer}}
.btn.primary{{background:var(--accent);border-color:var(--accent);color:#fff}}
.btn.ghost{{background:transparent}}
.hero{{padding:64px 0 40px}}
.hero-grid{{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:center}}
.eyebrow{{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}}
h1{{font-size:52px;line-height:1.06;letter-spacing:-.035em;margin:14px 0 16px}}
.lede{{font-size:18px;color:#40536D;max-width:560px}}
form{{display:flex;gap:10px;margin-top:26px;max-width:560px}}
input[type=url]{{flex:1;padding:14px 16px;border:1px solid #CFD8E6;border-radius:10px;font-size:15px;outline:none;background:#fff}}
input[type=url]:focus{{border-color:var(--accent);box-shadow:0 0 0 4px color-mix(in srgb,var(--accent) 16%,transparent)}}
.note{{font-size:12.5px;color:var(--muted);margin-top:10px}}
.proofline{{margin-top:14px;font-size:12.5px;color:#42556E;background:#fff;border:1px solid var(--line);
 border-radius:9px;padding:9px 12px;display:inline-block}}
.proofline b{{color:var(--ink)}}
.panel{{background:linear-gradient(160deg,{ink},#17325C);border-radius:20px;padding:26px;color:#fff;box-shadow:0 30px 60px -30px rgba(11,27,51,.55)}}
.panel .bar{{display:flex;justify-content:space-between;align-items:center;font-size:12px;color:#9DB5E8;letter-spacing:.08em;text-transform:uppercase}}
.panel h3{{font-size:20px;margin:12px 0 4px}}
.dial{{font-size:64px;font-weight:800;letter-spacing:-.04em;line-height:1}}
.rows{{margin-top:16px;display:flex;flex-direction:column;gap:9px}}
.row{{display:grid;grid-template-columns:1fr 46px;gap:10px;align-items:center;font-size:12.5px}}
.track{{height:8px;background:#20395F;border-radius:99px;overflow:hidden}}
.track i{{display:block;height:8px;border-radius:99px}}
.job{{display:none;margin-top:14px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}}
.job.show{{display:block}}
.stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:34px}}
.stat{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px}}
.stat b{{display:block;font-size:22px;letter-spacing:-.02em}}
.stat span{{font-size:12px;color:var(--muted)}}
section{{padding:56px 0}}
h2{{font-size:34px;letter-spacing:-.03em;margin:0 0 8px}}
.sub{{color:var(--muted);max-width:640px;margin-bottom:26px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:20px}}
.card h3{{font-size:16px;margin:0 0 6px}}
.card p{{font-size:13.5px;color:#4A5D76;margin:0}}
.icon{{width:34px;height:34px;border-radius:9px;background:#EDF2FF;color:var(--accent);display:grid;place-items:center;font-weight:800;margin-bottom:12px}}
.samples{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}
.previews{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-top:10px}}
.preview{{background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;box-shadow:0 20px 40px -30px rgba(11,27,51,.45);transition:.2s}}
.preview:hover{{transform:translateY(-4px);box-shadow:0 30px 50px -30px rgba(11,27,51,.5)}}
.preview img{{width:100%;display:block}}
.preview span{{display:block;padding:10px 12px;font-size:12px;color:var(--muted);border-top:1px solid var(--line)}}
.sample{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:18px;transition:.15s}}
.sample:hover{{transform:translateY(-2px);box-shadow:0 16px 30px -20px rgba(11,27,51,.4)}}
.sample-top{{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--muted)}}
.dot{{width:7px;height:7px;border-radius:99px;background:var(--accent)}}
.sample-score{{font-size:34px;font-weight:800;margin-top:10px;letter-spacing:-.03em}}
.sample-score small{{font-size:13px;color:var(--muted);font-weight:600;margin-left:4px;vertical-align:2px}}
.sample-meta{{font-size:12px;color:var(--muted)}}
.sample-link{{margin-top:10px;font-size:12.5px;font-weight:700;color:var(--accent)}}
.pricing{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}
.price{{background:#fff;border:1px solid var(--line);border-radius:16px;padding:24px;display:flex;flex-direction:column}}
.price.hot{{border-color:var(--accent);box-shadow:0 20px 40px -28px color-mix(in srgb,var(--accent) 60%,transparent)}}
.price .tag{{font-size:12px;font-weight:800;color:var(--accent);text-transform:uppercase;letter-spacing:.1em}}
.price .amount{{font-size:42px;font-weight:800;letter-spacing:-.04em;margin:6px 0}}
.price .amount small{{font-size:14px;color:var(--muted);font-weight:600}}
.price ul{{list-style:none;padding:0;margin:14px 0 20px;font-size:13.5px;color:#42556E;display:flex;flex-direction:column;gap:8px;flex:1}}
.price li::before{{content:"✓";color:var(--accent);font-weight:800;margin-right:8px}}
.faq{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.faq div{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px}}
.faq b{{display:block;margin-bottom:6px}}
.faq p{{margin:0;font-size:13.5px;color:#4A5D76}}
footer{{border-top:1px solid var(--line);padding:26px 0 50px;color:var(--muted);font-size:12.5px}}
.cta{{background:linear-gradient(135deg,{ink},{accent});color:#fff;border-radius:20px;padding:40px;display:flex;justify-content:space-between;gap:24px;align-items:center}}
.cta h2{{color:#fff}}
.cta p{{color:#DCE6FA;margin:0;max-width:560px}}
@media(max-width:900px){{.hero-grid,.grid,.pricing,.faq,.samples,.stats{{grid-template-columns:1fr}}h1{{font-size:38px}}.cta{{flex-direction:column;align-items:flex-start}}}}
</style>
</head>
<body>
<div class="wrap">
<nav>
  <a class="brand" href="/"><span class="mark">A</span>{html.escape(brand.name)}</a>
  <div class="navlinks">
    <a href="#what">What we check</a><a href="#samples">Samples</a><a href="#pricing">Pricing</a>
    <a class="btn primary" href="mailto:{html.escape(brand.email)}">Book a call</a>
  </div>
</nav>

<header class="hero">
  <div class="hero-grid">
    <div>
      <div class="eyebrow">{html.escape(brand.tagline)}</div>
      <h1>Is your website invisible to AI?</h1>
      <p class="lede">One audit, 100+ checks across search, AI-search readiness, speed, security, accessibility,
      content and privacy. Get a client-ready report with copy-paste fixes — in minutes, not weeks.</p>
      <form id="audit-form" action="{html.escape(form_action or '#')}" method="post">
        <input id="url" name="url" type="url" placeholder="yourbusiness.com" aria-label="Website address" required>
        <button id="run" class="btn primary" type="submit">Run free audit</button>
      </form>
      <div class="note">No signup required · Respects robots.txt · Reports are private to this instance</div>
      <div class="proofline">From our field study: <b>25 local sites</b> audited · average <b>63/100</b> ·
      <b>88%</b> had no llms.txt</div>
      <div class="job" id="job">
        <b>Audit in progress</b>
        <div id="progress" style="color:var(--muted);font-size:13px;margin:4px 0 10px">Starting…</div>
        <div id="result"></div>
      </div>
      <div class="stats">
        <div class="stat"><b>100+</b><span>checks</span></div>
        <div class="stat"><b>7</b><span>dimensions</span></div>
        <div class="stat"><b>~60s</b><span>per site</span></div>
        <div class="stat"><b>PDF</b><span>white-label</span></div>
      </div>
    </div>
    <div class="panel">
      <div class="bar"><span>Live example</span><span>auditlift</span></div>
      <h3>acme-dental.com</h3>
      <div class="dial">54<small style="font-size:18px;color:#9DB5E8;margin-left:10px;vertical-align:14px">/100</small></div>
      <div class="rows">
        <div class="row"><div><div class="track"><i style="width:62%;background:#6FA8FF"></i></div><span>Search foundations</span></div><b>62</b></div>
        <div class="row"><div><div class="track"><i style="width:22%;background:#FF6B6B"></i></div><span>AI readiness</span></div><b>22</b></div>
        <div class="row"><div><div class="track"><i style="width:48%;background:#FFC65C"></i></div><span>Speed</span></div><b>48</b></div>
        <div class="row"><div><div class="track"><i style="width:35%;background:#FF6B6B"></i></div><span>Security</span></div><b>35</b></div>
        <div class="row"><div><div class="track"><i style="width:58%;background:#FFC65C"></i></div><span>Content</span></div><b>58</b></div>
      </div>
    </div>
  </div>
</header>

<section id="what">
  <div class="eyebrow">What we check</div>
  <h2>Seven dimensions that decide whether a site earns money</h2>
  <p class="sub">Every finding includes evidence, why it matters, the exact fix and a copy-paste snippet.</p>
  <div class="grid">
    <div class="card"><div class="icon">01</div><h3>Search foundations</h3><p>Titles, descriptions, headings, canonicals, sitemaps, internal links, structured data and broken links.</p></div>
    <div class="card"><div class="icon">02</div><h3>AI search readiness</h3><p>llms.txt, GPTBot/ClaudeBot/PerplexityBot access, entity schema, FAQ markup, answer-first content and JS dependency.</p></div>
    <div class="card"><div class="icon">03</div><h3>Speed &amp; delivery</h3><p>Measured TTFB, HTML weight, CSS/JS payload, blocking resources, caching, image formats and third-party tags.</p></div>
    <div class="card"><div class="icon">04</div><h3>Security &amp; trust</h3><p>HTTPS/HSTS/CSP, TLS expiry, SPF/DMARC, exposed .env/.git files, cookies and leaked API keys.</p></div>
    <div class="card"><div class="icon">05</div><h3>Accessibility</h3><p>Labels, heading order, landmarks, focus traps, zoom, iframe titles and table headers.</p></div>
    <div class="card"><div class="icon">06</div><h3>Content &amp; conversion</h3><p>Value proposition, calls to action, proof, pricing transparency, readability and quantified claims.</p></div>
    <div class="card"><div class="icon">07</div><h3>Privacy &amp; compliance</h3><p>Privacy policy, cookie consent, tracker gating, terms, accessibility statement and ads.txt.</p></div>
    <div class="card"><div class="icon">08</div><h3>Lead finder</h3><p>Find local businesses from OpenStreetMap, enrich emails and phones, then audit them in bulk.</p></div>
    <div class="card"><div class="icon">09</div><h3>White-label output</h3><p>Your logo, colours, contact details and CTA in every HTML and PDF report. Batch mode for agencies.</p></div>
  </div>
</section>

<section id="preview">
  <div class="eyebrow">The deliverable</div>
  <h2>A report you can put your logo on</h2>
  <p class="sub">Cover, scorecard, findings and a fix pack — generated from the live site in about a minute.
  <a href="{preview_link}" target="_blank" rel="noopener"><b>Open a full sample PDF →</b></a></p>
  <div class="previews">
    <a class="preview" href="{preview_link}" target="_blank" rel="noopener"><img src="assets/report-p1.png" alt="Report cover"><span>White-label cover with score and scope</span></a>
    <a class="preview" href="{preview_link}" target="_blank" rel="noopener"><img src="assets/report-p3.png" alt="Scorecard page"><span>Seven scores against a real benchmark</span></a>
    <a class="preview" href="{preview_link}" target="_blank" rel="noopener"><img src="assets/report-p7.png" alt="Findings page"><span>Evidence, impact and the exact fix</span></a>
  </div>
</section>

<section id="samples">
  <div class="eyebrow">Proof</div>
  <h2>Sample reports</h2>
  <p class="sub">Real audits generated by this engine.</p>
  <div class="samples">{sample_cards}</div>
</section>

<section id="pricing">
  <div class="eyebrow">Pricing</div>
  <h2>Start with one audit. Scale to a service.</h2>
  <p class="sub">No subscription required to try it. Prices are what agencies charge for the same deliverable.</p>
  <div class="pricing">
    <div class="price">
      <div class="tag">Starter audit</div>
      <div class="amount">$49<small> one-off</small></div>
      <ul><li>1 site, up to 10 pages</li><li>HTML + PDF report</li><li>Prioritised fixes</li><li>Delivered in 24h</li></ul>
      <a class="btn" href="mailto:{html.escape(brand.email)}?subject=Starter%20audit">Order starter</a>
    </div>
    <div class="price hot">
      <div class="tag">Pro audit</div>
      <div class="amount">$99<small> one-off</small></div>
      <ul><li>Up to 25 pages</li><li>Copy-paste fix pack</li><li>30/60/90 roadmap</li><li>30-min walkthrough</li><li>Re-audit after fixes</li></ul>
      <a class="btn primary" href="mailto:{html.escape(brand.email)}?subject=Pro%20audit">Order pro</a>
    </div>
    <div class="price">
      <div class="tag">Agency</div>
      <div class="amount">$299<small>/month</small></div>
      <ul><li>Unlimited white-label reports</li><li>Batch audits</li><li>Lead finder</li><li>Priority support</li></ul>
      <a class="btn" href="mailto:{html.escape(brand.email)}?subject=Agency%20plan">Talk to us</a>
    </div>
  </div>
</section>

<section>
  <div class="cta">
    <div>
      <h2>Want the fixes implemented for you?</h2>
      <p>{html.escape(brand.cta_text)}</p>
    </div>
    <a class="btn" style="background:#fff;color:{ink};border:0" href="{html.escape(brand.cta_url or ('mailto:' + brand.email))}">Book a call</a>
  </div>
</section>

<section id="faq">
  <div class="eyebrow">FAQ</div>
  <h2>Questions, answered</h2>
  <div class="faq" style="margin-top:20px">
    <div><b>Is this a real crawl?</b><p>Yes. The engine fetches your pages, headers, TLS certificate, DNS records and security files directly. It does not guess from a database.</p></div>
    <div><b>How long does it take?</b><p>About a minute for 10–20 pages, depending on the site. PDF generation adds a few seconds.</p></div>
    <div><b>Can I white-label it?</b><p>Yes. Edit brand.json with your name, colours and contact details; every report uses them.</p></div>
    <div><b>Does it respect privacy?</b><p>The crawler identifies itself, respects robots.txt and only reads public pages. Reports stay on your instance.</p></div>
    <div><b>What about JavaScript sites?</b><p>Content is read from raw HTML. If a site renders everything client-side, the report flags it as an AI-visibility risk.</p></div>
    <div><b>Can I audit many sites?</b><p>Yes — use <code>auditlift batch sites.csv</code> or the agency plan for unlimited reports.</p></div>
  </div>
</section>

<footer>
  <div class="wrap" style="padding:0">
    <b>{html.escape(brand.name)}</b> · {html.escape(brand.tagline)}<br>
    {html.escape(brand.email)} {('· ' + html.escape(brand.phone)) if brand.phone else ''} {('· ' + html.escape(brand.address)) if brand.address else ''}<br>
    <a href="/privacy">Privacy</a> · <a href="/terms">Terms</a> ·
    <span style="opacity:.7">© {time.strftime('%Y')} {html.escape(brand.name)}. Reports are diagnostic opinions, not legal advice.</span>
  </div>
</footer>
</div>
<script>const ENDPOINT = {json.dumps(endpoint)}; const STATIC = {str(static).lower()};</script>
{js}
</body>
</html>"""


# ------------------------------------------------------------------- security
def _is_public_url(url: str) -> bool:
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.hostname:
        return False
    from .net import host_is_public

    return host_is_public(url)


def _client_ip(handler) -> str:
    return handler.headers.get("X-Forwarded-For", handler.client_address[0]).split(",")[0].strip()


def _rate_ok(ip: str, limit: int = 5, window: int = 3600) -> bool:
    now = time.time()
    with LOCK:
        hits = [t for t in RATE.get(ip, []) if now - t < window]
        if len(hits) >= limit:
            RATE[ip] = hits
            return False
        hits.append(now)
        RATE[ip] = hits
    return True


# ---------------------------------------------------------------------- jobs
def start_job(url: str, brand: Brand) -> dict:
    job_id = uuid.uuid4().hex[:12]
    job = {"id": job_id, "status": "queued", "progress": "Queued…", "url": url, "report": "", "pdf": "", "error": "",
           "created": time.time()}
    with LOCK:
        JOBS[job_id] = job
    _persist_jobs()
    POOL.submit(_run_job, job_id, url, brand)
    return job


def _persist_jobs() -> None:
    if not JOBS_FILE:
        return
    try:
        keep = {k: v for k, v in JOBS.items() if v.get("status") in ("done", "error")}
        with LOCK:
            with open(JOBS_FILE, "w", encoding="utf-8") as fh:
                json.dump(keep, fh, indent=1, ensure_ascii=False)
    except Exception:
        pass


def _load_jobs() -> None:
    if not JOBS_FILE or not os.path.exists(JOBS_FILE):
        return
    try:
        with open(JOBS_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        now = time.time()
        for k, v in data.items():
            if now - float(v.get("created", now)) < 60 * 60 * 24 * 30:
                JOBS[k] = v
    except Exception:
        pass


def _run_job(job_id: str, url: str, brand: Brand) -> None:
    job = JOBS[job_id]
    job.update(status="running", progress="Crawling…")

    def progress(msg: str) -> None:
        job["progress"] = msg

    try:
        public = os.environ.get("AUDITLIFT_PUBLIC", "") not in ("", "0", "false")
        opts = AuditOptions(
            max_pages=1 if public else 14,
            pdf=not public,
            formats="html" if public else "html,pdf,json",
            watermark=public,
            deny_private=True,
            output_dir=os.path.join(OUT_DIR, "jobs", job_id),
            delay=0.25,
            company="",
        )
        result, paths = audit(url, opts, brand, progress)
        if (result.meta or {}).get("unreachable"):
            job.update(status="error", progress="The site could not be reached.",
                       error="No page could be fetched. Check the URL or try a different network.")
            _persist_jobs()
            return
        job["score"] = result.overall
        job["grade"] = result.grade
        job["report"] = f"/report/{job_id}"
        job["pdf"] = f"/report/{job_id}.pdf"
        job["json"] = f"/report/{job_id}.json"
        job["html_path"] = paths.get("html", "")
        job["pdf_path"] = paths.get("pdf", "")
        job["dir"] = paths.get("dir", "")
        job.update(status="done", progress=f"Done — {result.overall}/100 ({result.grade})")
    except Exception as exc:
        job.update(status="error", error=str(exc)[:300], progress=f"Error: {exc}")
    _persist_jobs()


def _load_samples(out: str) -> List[dict]:
    found = []
    roots = [os.path.join(out, "samples"), os.path.join(out, "jobs"), out, "samples"]
    seen = set()
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dirpath, _dirs, files in os.walk(root):
            if "report.html" not in files:
                continue
            jpath = os.path.join(dirpath, "report.json")
            score = grade = date = ""
            domain = os.path.basename(dirpath).rsplit("-", 1)[0]
            if os.path.exists(jpath):
                try:
                    data = json.load(open(jpath, encoding="utf-8"))
                    score = data.get("overall")
                    grade = data.get("grade")
                    date = (data.get("started_at") or "")[:10]
                    domain = (data.get("final_url") or domain).replace("https://", "").replace("http://", "").split("/")[0]
                except Exception:
                    pass
            key = os.path.abspath(dirpath)
            if key in seen:
                continue
            seen.add(key)
            rel = os.path.relpath(os.path.abspath(dirpath), os.getcwd())
            found.append({
                "domain": domain, "score": score, "grade": grade, "date": date,
                "href": f"/files/{rel}/report.html",
                "priority": 0 if "samples" in dirpath.replace(os.sep, "/").split("/") else 1,
            })
    found.sort(key=lambda x: x.get("date", ""), reverse=True)
    found.sort(key=lambda x: x.get("priority", 1))
    unique = []
    seen_domains = set()
    for item in found:
        key = (item.get("domain") or "").lower()
        if key in seen_domains:
            continue
        seen_domains.add(key)
        unique.append(item)
    return unique


# -------------------------------------------------------------------- handler
class Handler(BaseHTTPRequestHandler):
    server_version = "AuditLift/1.0"

    def log_message(self, fmt, *args):  # quieter logs
        if os.environ.get("AUDITLIFT_VERBOSE"):
            super().log_message(fmt, *args)

    def _send(self, code: int, body: bytes, ctype: str = "text/html; charset=utf-8",
              extra: Optional[dict] = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
            "script-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'self'; base-uri 'self'",
        )
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def _json(self, code: int, data: dict) -> None:
        self._send(code, json.dumps(data).encode(), "application/json")

    def do_GET(self) -> None:
        path = urllib.parse.urlsplit(self.path).path
        if path in ("/", "/index.html"):
            samples = _load_samples(OUT_DIR)
            return self._send(200, landing_html(BRAND, samples).encode())
        if path in ("/privacy", "/privacy.html"):
            return self._serve_file("privacy.html", os.path.join(os.getcwd(), "landing"))
        if path in ("/terms", "/terms.html"):
            return self._serve_file("terms.html", os.path.join(os.getcwd(), "landing"))
        if path == "/health":
            return self._json(200, {"ok": True, "jobs": len(JOBS)})
        if path.startswith("/api/status/"):
            job_id = path.rsplit("/", 1)[-1]
            job = JOBS.get(job_id)
            if not job:
                return self._json(404, {"error": "unknown job"})
            return self._json(200, {k: job.get(k) for k in ("status", "progress", "report", "pdf", "json", "error", "score", "grade")})
        if path.startswith("/report/"):
            return self._serve_report(path)
        if path.startswith("/assets/"):
            return self._serve_file(path[len("/assets/"):], os.path.join(os.getcwd(), "landing", "assets"))
        if path.startswith("/files/"):
            rel = urllib.parse.unquote(path[len("/files/"):])
            full = os.path.abspath(os.path.join(os.getcwd(), os.path.normpath(rel)))
            allowed = [os.path.abspath(OUT_DIR), os.path.abspath("samples")]
            if not any(full == a or full.startswith(a + os.sep) for a in allowed):
                return self._send(403, b"Forbidden")
            return self._serve_file(rel, os.getcwd())
        return self._send(404, b"<h1>Not found</h1>")

    def do_POST(self) -> None:
        path = urllib.parse.urlsplit(self.path).path
        if path != "/api/audit":
            return self._json(404, {"error": "not found"})
        ip = _client_ip(self)
        if not _rate_ok(ip):
            return self._json(429, {"error": "Too many audits from this address. Try again later."})
        length = int(self.headers.get("Content-Length") or 0)
        if length > 100_000:
            return self._json(413, {"error": "payload too large"})
        raw = self.rfile.read(length) if length else b""
        url = ""
        try:
            data = json.loads(raw or b"{}")
            url = data.get("url", "")
            if TOKEN and data.get("token") != TOKEN and self.headers.get("X-Audit-Token") != TOKEN:
                return self._json(401, {"error": "invalid token"})
        except Exception:
            form = urllib.parse.parse_qs(raw.decode("utf-8", "ignore"))
            url = (form.get("url") or [""])[0]
        url = ensure_scheme(url.strip())
        if not url or "." not in urllib.parse.urlsplit(url).netloc:
            return self._json(400, {"error": "Enter a valid website address."})
        if not _is_public_url(url):
            return self._json(400, {"error": "Only public websites can be audited."})
        job = start_job(url, BRAND)
        return self._json(200, {"id": job["id"], "status": job["status"]})

    # ---------------------------------------------------------------- files
    def _serve_report(self, path: str) -> None:
        job_id = path[len("/report/"):]
        kind = "html"
        if job_id.endswith(".pdf"):
            job_id, kind = job_id[:-4], "pdf"
        elif job_id.endswith(".json"):
            job_id, kind = job_id[:-5], "json"
        job = JOBS.get(job_id)
        if not job or job.get("status") != "done":
            return self._send(404, b"<h1>Report not ready</h1>")
        target = job.get("html_path") if kind == "html" else job.get("pdf_path") if kind == "pdf" else None
        if kind == "json":
            jpath = os.path.join(job.get("dir", ""), "report.json")
            return self._serve_file(jpath, os.path.dirname(jpath))
        if not target:
            return self._send(404, b"<h1>File not available</h1>")
        with open(target, "rb") as fh:
            body = fh.read()
        ctype = "application/pdf" if kind == "pdf" else "text/html; charset=utf-8"
        self._send(200, body, ctype, {"Cache-Control": "no-store"})

    def _serve_file(self, rel: str, root: str) -> None:
        rel = urllib.parse.unquote(rel)
        safe = os.path.normpath(rel).lstrip(os.sep)
        if safe.startswith(".."):
            return self._send(403, b"Forbidden")
        root = os.path.abspath(root)
        full = os.path.abspath(os.path.join(root, safe))
        if not full.startswith(root + os.sep) and full != root:
            return self._send(403, b"Forbidden")
        if not os.path.isfile(full):
            return self._send(404, b"<h1>Not found</h1>")
        ctype = "text/html; charset=utf-8"
        if full.endswith(".pdf"):
            ctype = "application/pdf"
        elif full.endswith(".json"):
            ctype = "application/json"
        elif full.endswith(".png"):
            ctype = "image/png"
        elif full.endswith(".svg"):
            ctype = "image/svg+xml"
        elif full.endswith((".jpg", ".jpeg")):
            ctype = "image/jpeg"
        elif full.endswith(".webp"):
            ctype = "image/webp"
        elif full.endswith(".css"):
            ctype = "text/css"
        elif full.endswith(".txt"):
            ctype = "text/plain; charset=utf-8"
        with open(full, "rb") as fh:
            self._send(200, fh.read(), ctype)


def serve(host: str = "127.0.0.1", port: int = 8080, out: str = "reports",
          brand_path: Optional[str] = None, token: str = "", demo: bool = True) -> None:
    global OUT_DIR, BRAND, TOKEN, JOBS_FILE
    OUT_DIR = out
    BRAND = Brand.load(brand_path) if brand_path else Brand()
    TOKEN = token or os.environ.get("AUDITLIFT_TOKEN", "")
    os.makedirs(os.path.join(out, "jobs"), exist_ok=True)
    JOBS_FILE = os.path.join(os.path.abspath(out), "jobs", "_jobs.json")
    _load_jobs()
    httpd = ThreadingHTTPServer((host, port), Handler)
    print(f"  {BRAND.name} running at http://{host}:{port}")
    print(f"  Reports: {os.path.abspath(out)}")
    if TOKEN:
        print("  Token required for new audits")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n  Stopped.")
        httpd.server_close()
