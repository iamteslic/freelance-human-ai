"""AccessCheck orchestration."""
from __future__ import annotations

import json
import os
import re
import time
from dataclasses import asdict
from datetime import datetime
from typing import Dict, Tuple

from .engine import Report, run
from .report import build_pdf, fixpack, render_html


def slug(value: str) -> str:
    value = re.sub(r"^https?://", "", value or "")
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")[:80] or "site"


def audit_domain(target: str, out: str = "reports", pdf: bool = True, progress=None) -> Tuple[Report, Dict[str, str]]:
    from auditlift.config import AuditOptions

    opts = AuditOptions(max_pages=25, pdf=False, formats="json", charts=False, fixpack=False,
                        delay=0.25, timeout=15, connect_timeout=8)
    t0 = time.monotonic()
    report = run(target, opts, progress=progress)
    report.duration_s = round(time.monotonic() - t0, 1)
    outdir = os.path.join(out, f"{slug(report.domain)}-{datetime.now().strftime('%Y%m%d-%H%M')}")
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
    return report, paths


def to_json(report: Report) -> Dict:
    return {
        "domain": report.domain,
        "final_url": report.final_url,
        "overall": report.overall,
        "grade": report.grade,
        "started_at": report.started_at,
        "duration_s": report.duration_s,
        "pages": len(report.pages),
        "ecommerce": report.ecommerce,
        "statement": {
            "found": report.statement.found,
            "url": report.statement.url,
            "score": report.statement.score,
            "conformance": report.statement.conformance,
            "review_date": report.statement.review_date,
            "contact": report.statement.contact,
            "gaps": report.statement.gaps,
            "enforcement": report.statement.enforcement,
        },
        "categories": [{"key": c.key, "name": c.name, "score": c.score, "benchmark": c.benchmark, "grade": c.grade}
                       for c in report.categories],
        "findings": [asdict(f) for f in report.findings],
        "warnings": report.warnings,
    }
