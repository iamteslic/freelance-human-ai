"""Orchestration for MailHealth audits."""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict
from datetime import datetime
from typing import Dict, Optional, Tuple

from .checks import Report, run
from .dns import collect, normalise_domain, valid_domain
from .report import build_pdf, fixpack, render_html


def slug(domain: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", domain).strip("-")[:80] or "domain"


def audit_domain(domain: str, out: str = "reports", pdf: bool = True,
                 progress=None) -> Tuple[Report, Dict[str, str]]:
    domain = normalise_domain(domain)
    if not valid_domain(domain):
        raise ValueError("Enter a valid domain, for example acme.com")
    t0 = time.monotonic()
    if progress:
        progress(f"Collecting DNS for {domain} …")
    data = collect(domain)
    if progress:
        progress("Analysing SPF, DKIM, DMARC, infrastructure and reputation …")
    report = run(domain, data, duration_s=time.monotonic() - t0)
    outdir = os.path.join(out, f"{slug(domain)}-{datetime.now().strftime('%Y%m%d-%H%M')}")
    os.makedirs(os.path.join(outdir, "fixes"), exist_ok=True)
    paths: Dict[str, str] = {"dir": outdir}
    for name, content in fixpack(report).items():
        with open(os.path.join(outdir, "fixes", name), "w", encoding="utf-8") as fh:
            fh.write(content)
    if progress:
        progress("Rendering HTML …")
    html_path = os.path.join(outdir, "report.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(render_html(report))
    paths["html"] = html_path
    if pdf:
        if progress:
            progress("Rendering PDF …")
        p = build_pdf(report, os.path.join(outdir, "report.pdf"))
        if p:
            paths["pdf"] = p
    jpath = os.path.join(outdir, "report.json")
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump(to_json(report), fh, indent=2, ensure_ascii=False)
    paths["json"] = jpath
    if progress:
        progress(f"Done — {report.overall:.0f}/100 ({report.grade})")
    return report, paths


def to_json(report: Report) -> Dict:
    d = report.data
    return {
        "domain": report.domain,
        "overall": report.overall,
        "grade": report.grade,
        "started_at": report.started_at,
        "duration_s": report.duration_s,
        "provider": report.provider,
        "categories": [
            {"key": c.key, "name": c.name, "score": c.score, "benchmark": c.benchmark, "grade": c.grade}
            for c in report.categories
        ],
        "checks": [asdict(c) for c in report.checks],
        "spf": {"present": report.spf.present, "records": report.spf.records,
                "lookups": report.spf.lookups, "all": report.spf.all_qualifier},
        "dmarc": {"present": report.dmarc.present, "policy": report.dmarc.policy,
                  "pct": report.dmarc.pct, "rua": report.dmarc.rua},
        "dkim": {"selectors": report.dkim.valid},
        "mx": d.mx,
        "dnssec": bool(d.ds),
        "blacklists": d.blacklists,
        "errors": d.errors,
    }
