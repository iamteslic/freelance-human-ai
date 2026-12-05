"""Recurring client re-audits: run a list, compare with the previous run, draft emails."""
from __future__ import annotations

import csv
import json
import os
from email.message import EmailMessage
from typing import Dict, List

from .config import AuditOptions, Brand
from .engine import audit, previous_audit, slug


def _read_clients(path: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    with open(path, "r", encoding="utf-8-sig") as fh:
        if path.lower().endswith(".json"):
            for item in json.load(fh):
                rows.append({k: str(v or "") for k, v in item.items()})
        else:
            for row in csv.DictReader(fh):
                rows.append({(k or "").strip().lower(): (v or "").strip() for k, v in row.items()})
    out = []
    for row in rows:
        url = row.get("url") or row.get("website") or row.get("domain") or ""
        if not url:
            continue
        out.append({
            "url": url,
            "company": row.get("company") or row.get("name") or "",
            "email": row.get("email") or "",
        })
    return out


def _diff(prev: Dict[str, object] | None, result) -> Dict[str, object]:
    if not prev:
        return {"fixed": [], "new": [], "still": [], "delta": None, "prev_score": None}
    prev_checks = prev.get("checks") or {}
    fixed, new, still = [], [], []
    for c in result.checks:
        before = prev_checks.get(c.id)
        if before in ("fail", "warn") and c.status == "pass":
            fixed.append(c)
        elif before == "pass" and c.status in ("fail", "warn"):
            new.append(c)
        elif before in ("fail", "warn") and c.status in ("fail", "warn"):
            still.append(c)
    return {
        "fixed": fixed,
        "new": new,
        "still": still,
        "delta": round(result.overall - float(prev.get("overall") or 0), 1),
        "prev_score": float(prev.get("overall") or 0),
        "prev_date": prev.get("date"),
    }


def _draft(result, diff, company: str, brand: Brand, report_path: str) -> tuple[str, str]:
    domain = result.final_url.replace("https://", "").replace("http://", "").split("/")[0]
    subject = f"{company or domain} re-audit — {result.overall:.0f}/100"
    delta = diff.get("delta")
    if delta is None:
        lead = f"This is the first stored audit for {domain}: {result.overall:.0f}/100 ({result.grade})."
    else:
        lead = (f"The re-audit is done. {result.overall:.0f}/100 ({result.grade}), "
                f"versus {diff['prev_score']:.0f} last time ({delta:+.1f} points).")
    fixed = diff.get("fixed") or []
    new = diff.get("new") or []
    still = diff.get("still") or []
    lines = [f"Hi,", "", lead, ""]
    if fixed:
        lines.append(f"Fixed since last time ({len(fixed)}):")
        lines += [f"- {c.title}" for c in fixed[:8]]
        lines.append("")
    if new:
        lines.append(f"New issues ({len(new)}):")
        lines += [f"- {c.title}" for c in new[:8]]
        lines.append("")
    if still:
        lines.append(f"Still open ({len(still)}). The top three:")
        lines += [f"- {c.evidence[:140]}" for c in still[:3]]
        lines.append("")
    lines += [
        "The full report and the fix pack are attached.",
        "",
        brand.name,
        brand.email,
        brand.address,
    ]
    return subject, "\n".join(lines)


def run_monitor(
    clients_path: str,
    out: str,
    brand: Brand,
    base: AuditOptions,
    limit: int = 0,
    progress=None,
) -> Dict[str, object]:
    clients = _read_clients(clients_path)
    if limit:
        clients = clients[:limit]
    os.makedirs(out, exist_ok=True)
    rows: List[Dict[str, object]] = []
    for i, client in enumerate(clients, 1):
        if progress:
            progress(f"[{i}/{len(clients)}] {client['url']}")
        prev = previous_audit(out, client["url"])
        opts = AuditOptions(**base.to_dict())
        opts.output_dir = out
        opts.company = client["company"]
        opts.competitors = []
        opts.pdf = True
        opts.formats = "html,pdf,json"
        try:
            result, paths = audit(client["url"], opts, brand, None)
        except Exception as exc:
            rows.append({**client, "score": "", "delta": "", "fixed": "", "new": "", "error": str(exc)[:160]})
            continue
        if (result.meta or {}).get("unreachable"):
            rows.append({**client, "score": 0, "delta": "", "fixed": "", "new": "", "error": "unreachable"})
            continue
        diff = _diff(prev, result)
        subject, body = _draft(result, diff, client["company"], brand, paths.get("html", ""))
        domain = slug(result.final_url or result.target)
        ddir = os.path.join(out, "drafts")
        os.makedirs(ddir, exist_ok=True)
        txt_path = os.path.join(ddir, f"{domain}.txt")
        with open(txt_path, "w", encoding="utf-8") as fh:
            fh.write(f"To: {client['email']}\nSubject: {subject}\n\n{body}")
        eml_path = os.path.join(ddir, f"{domain}.eml")
        msg = EmailMessage()
        msg["To"] = client["email"]
        msg["From"] = f"{brand.name} <{brand.email}>"
        msg["Subject"] = subject
        msg.set_content(body)
        with open(eml_path, "wb") as fh:
            fh.write(msg.as_bytes())
        rows.append({
            **client,
            "score": result.overall,
            "grade": result.grade,
            "delta": diff.get("delta"),
            "fixed": len(diff.get("fixed") or []),
            "new": len(diff.get("new") or []),
            "still": len(diff.get("still") or []),
            "report": paths.get("pdf") or paths.get("html", ""),
            "draft": txt_path,
            "error": "",
        })
    _write_summary(out, rows)
    return {"rows": rows, "summary": os.path.join(out, "monitor-summary.csv"),
            "markdown": os.path.join(out, "monitor-summary.md")}


def _write_summary(out: str, rows: List[Dict[str, object]]) -> None:
    fields = ["url", "company", "email", "score", "grade", "delta", "fixed", "new", "still", "report", "draft", "error"]
    csv_path = os.path.join(out, "monitor-summary.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for row in rows:
            w.writerow({k: row.get(k, "") for k in fields})
    lines = ["# Monthly re-audit", "", "| Client | Score | Delta | Fixed | New | Report |", "|---|---|---|---|---|---|"]
    for row in rows:
        delta = row.get("delta")
        d = f"{delta:+.1f}" if isinstance(delta, (int, float)) else ""
        lines.append(
            f"| {row.get('company') or row.get('url')} | {row.get('score','')} | {d} | "
            f"{row.get('fixed','')} | {row.get('new','')} | {os.path.basename(str(row.get('report','')))} |"
        )
    with open(os.path.join(out, "monitor-summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
