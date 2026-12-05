"""Audit orchestration: crawl → analyse → report artifacts."""
from __future__ import annotations

import dataclasses
import json
import os
import re
import sqlite3
import urllib.parse
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from .config import AuditOptions, Brand
from .crawl import Crawler
from .fixes import build_fixpack
from .models import AuditResult
from . import badge as badge_mod
from . import charts as chartmod
from .report import html as htmlmod
from .report import pdf as pdfmod
from .score import analyse


def slug(value: str) -> str:
    value = re.sub(r"^https?://", "", value or "")
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")
    return value[:80] or "site"


def audit(target: str, opts: AuditOptions, brand: Brand, progress=None) -> Tuple[AuditResult, Dict[str, str]]:
    def note(msg: str) -> None:
        if progress:
            try:
                progress(msg)
            except Exception:
                pass

    note(f"Crawling {target} …")
    site = Crawler(target, opts).run()
    note(f"Analysing {len(site.pages)} page(s) …")
    result = analyse(site, opts)

    outdir = os.path.join(opts.output_dir, f"{slug(result.final_url or result.target)}-{datetime.now().strftime('%Y%m%d-%H%M')}")
    os.makedirs(os.path.join(outdir, "fixes"), exist_ok=True)

    if opts.competitors:
        note("Auditing competitors …")
        comps = []
        for cu in list(opts.competitors)[:3]:
            try:
                copts = AuditOptions(**opts.to_dict())
                copts.competitors = []
                copts.max_pages = min(3, opts.max_pages)
                copts.pdf = False
                copts.charts = False
                copts.fixpack = False
                copts.formats = "json"
                copts.output_dir = os.path.join(outdir, "competitors")
                cres, _ = audit(cu, copts, brand, None)
                comps.append({
                    "url": cres.final_url or cres.target,
                    "overall": cres.overall,
                    "grade": cres.grade,
                    "cats": {c.key: c.score for c in cres.categories},
                })
            except Exception as exc:
                result.warnings.append(f"Competitor audit failed for {cu}: {exc}")
        result.meta["competitors"] = comps

    note("Generating charts …")
    charts: Dict[str, str] = {}
    try:
        if not opts.charts:
            raise RuntimeError("charts disabled")
        charts["gauge"] = chartmod.gauge(result.overall, os.path.join(outdir, "score-gauge.png"), brand.color)
        charts["gauge_dark"] = chartmod.gauge(
            result.overall, os.path.join(outdir, "score-gauge-dark.png"), brand.color, dark=True
        )
        charts["bars"] = chartmod.category_bars(result.categories, os.path.join(outdir, "category-bars.png"), brand.color)
        charts["matrix"] = chartmod.priority_matrix(result.checks, os.path.join(outdir, "priority-matrix.png"))
    except Exception as exc:
        if "charts disabled" not in str(exc):
            result.warnings.append(f"Chart rendering skipped: {exc}")

    previous = previous_audit(opts.output_dir, result.final_url or result.target)
    history = history_points(opts.output_dir, result.final_url or result.target)
    history = history + [(datetime.now().strftime("%d %b %Y"), result.overall)]
    if len(history) >= 2:
        try:
            charts["history"] = chartmod.history_line(history, os.path.join(outdir, "history.png"))
        except Exception:
            pass

    note("Writing fix pack …")
    fixpack = build_fixpack(result, brand) if opts.fixpack else {}
    try:
        badge_paths = badge_mod.make_badge(
            result.overall, brand.name, outdir, url=brand.website
        )
        import shutil as _shutil

        _shutil.copyfile(badge_paths["snippet"], os.path.join(outdir, "fixes", "badge-embed.html"))
        paths_badge = badge_paths
        result.meta["badge"] = True
    except Exception as exc:
        result.warnings.append(f"Badge generation skipped: {exc}")
        paths_badge = {}
    for name, content in fixpack.items():
        path = os.path.join(outdir, "fixes", name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)

    paths: Dict[str, str] = {"dir": outdir}
    if paths_badge:
        paths["badge"] = paths_badge.get("svg", "")
        paths["badge_png"] = paths_badge.get("png", "")

    if "html" in opts.formats or "pdf" in opts.formats:
        note("Rendering HTML report …")
        html_doc = htmlmod.render(result, brand, opts, charts, fixpack, history, previous)
        html_path = os.path.join(outdir, "report.html")
        with open(html_path, "w", encoding="utf-8") as fh:
            fh.write(html_doc)
        paths["html"] = html_path

    if opts.pdf and "pdf" in opts.formats:
        note("Rendering PDF (LibreOffice) …")
        cover = pdfmod.build_cover(result, brand, opts, charts)
        body = pdfmod.build_body(result, brand, opts, charts, fixpack, previous)
        pdf_path = pdfmod.write_pdf([cover, body], os.path.join(outdir, "report.pdf"))
        if pdf_path:
            paths["pdf"] = pdf_path
        else:
            result.warnings.append("PDF rendering was unavailable; the HTML report is print-ready.")

    if "json" in opts.formats:
        data = to_json(result, opts)
        jpath = os.path.join(outdir, "report.json")
        with open(jpath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        paths["json"] = jpath

    record_history(opts.output_dir, result)
    note(f"Done — score {result.overall}/100 ({result.grade}).")
    return result, paths


def to_json(result: AuditResult, opts: AuditOptions) -> Dict:
    return {
        "target": result.target,
        "final_url": result.final_url,
        "started_at": result.started_at,
        "duration_s": result.duration_s,
        "overall": result.overall,
        "grade": result.grade,
        "page_count": result.page_count,
        "request_count": result.request_count,
        "categories": [
            {
                "key": c.key,
                "name": c.name,
                "score": c.score,
                "benchmark": c.benchmark,
                "weight": c.weight,
                "grade": c.grade,
            }
            for c in result.categories
        ],
        "checks": [
            {
                "id": c.id,
                "category": c.category,
                "title": c.title,
                "status": c.status,
                "weight": c.weight,
                "evidence": c.evidence,
                "why": c.why,
                "fix": c.fix,
                "impact": c.impact,
                "effort": c.effort,
                "priority": c.priority,
                "snippet": c.snippet,
            }
            for c in result.checks
        ],
        "tech": result.tech,
        "tls": result.tls,
        "dns": result.dns,
        "email_auth": result.meta.get("email_auth", {}),
        "robots_ai": result.robots_ai,
        "sitemap_urls": result.sitemap_urls[:200],
        "pages": [
            {
                "url": p.url,
                "status": p.status,
                "title": p.title,
                "words": p.word_count,
                "ttfb_ms": p.time_to_first_byte_ms,
                "total_ms": p.total_ms,
                "bytes": p.html_bytes,
            }
            for p in result.pages
        ],
        "broken_links": result.broken_links,
        "warnings": result.warnings,
        "meta": result.meta,
        "company": opts.company,
        "auditor": "AuditLift",
    }


# --------------------------------------------------------------------- history
def _db_path(output_dir: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    return os.path.join(output_dir, "_history.db")


def record_history(output_dir: str, result: AuditResult) -> None:
    try:
        con = sqlite3.connect(_db_path(output_dir))
        con.execute(
            "CREATE TABLE IF NOT EXISTS audits (domain TEXT, date TEXT, overall REAL, grade TEXT, cats TEXT, url TEXT, checks TEXT)"
        )
        cols = [row[1] for row in con.execute("PRAGMA table_info(audits)")]
        if "checks" not in cols:
            con.execute("ALTER TABLE audits ADD COLUMN checks TEXT")
        checks = {c.id: c.status for c in result.checks}
        con.execute(
            "INSERT INTO audits VALUES (?,?,?,?,?,?,?)",
            (
                urllib.parse.urlsplit(result.final_url or result.target).netloc,
                datetime.now(timezone.utc).isoformat(),
                result.overall,
                result.grade,
                json.dumps({c.key: c.score for c in result.categories}),
                result.final_url,
                json.dumps(checks),
            ),
        )
        con.commit()
        con.close()
    except Exception:
        pass


def history_points(output_dir: str, url: str, limit: int = 12) -> List[Tuple[str, float]]:
    try:
        domain = urllib.parse.urlsplit(url).netloc
        con = sqlite3.connect(_db_path(output_dir))
        rows = con.execute(
            "SELECT date, overall FROM audits WHERE domain=? ORDER BY date ASC LIMIT ?", (domain, limit)
        ).fetchall()
        con.close()
        out = []
        for date, score in rows:
            try:
                label = datetime.fromisoformat(date).strftime("%d %b")
            except Exception:
                label = date[:10]
            out.append((label, float(score)))
        return out
    except Exception:
        return []


def previous_audit(output_dir: str, url: str) -> Optional[Dict[str, object]]:
    """The most recent stored audit for this domain (before the current run)."""
    try:
        domain = urllib.parse.urlsplit(url).netloc
        con = sqlite3.connect(_db_path(output_dir))
        con.execute(
            "CREATE TABLE IF NOT EXISTS audits (domain TEXT, date TEXT, overall REAL, grade TEXT, cats TEXT, url TEXT)"
        )
        cols = [row[1] for row in con.execute("PRAGMA table_info(audits)")]
        if "checks" not in cols:
            con.close()
            return None
        row = con.execute(
            "SELECT date, overall, grade, checks FROM audits WHERE domain=? ORDER BY date DESC LIMIT 1",
            (domain,),
        ).fetchone()
        con.close()
        if not row:
            return None
        checks = json.loads(row[3]) if row[3] else {}
        return {"date": row[0], "overall": row[1], "grade": row[2], "checks": checks}
    except Exception:
        return None


def latest(output_dir: str, domain: str) -> Optional[str]:
    try:
        con = sqlite3.connect(_db_path(output_dir))
        row = con.execute(
            "SELECT url FROM audits WHERE domain=? ORDER BY date DESC LIMIT 1", (domain,)
        ).fetchone()
        con.close()
        return row[0] if row else None
    except Exception:
        return None
