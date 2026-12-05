"""Recurring domain checks with score deltas and email drafts."""
from __future__ import annotations

import csv
import json
import os
from email.message import EmailMessage
from typing import Dict, List, Optional

from .brand import BRAND
from .service import audit_domain


def _clients(path: str) -> List[Dict[str, str]]:
    rows = []
    with open(path, "r", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            domain = row.get("domain") or row.get("url") or row.get("website") or ""
            if domain:
                rows.append({"domain": domain, "company": row.get("company") or row.get("name") or "",
                             "email": row.get("email") or ""})
    return rows


def _history_path(out: str) -> str:
    return os.path.join(out, "_history.json")


def _load_history(out: str) -> Dict[str, dict]:
    try:
        with open(_history_path(out), "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def _save_history(out: str, data: Dict[str, dict]) -> None:
    os.makedirs(out, exist_ok=True)
    with open(_history_path(out), "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def _diff(prev: Optional[dict], checks: Dict[str, str]) -> Dict[str, List[str]]:
    if not prev:
        return {"fixed": [], "new": [], "still": []}
    before = prev.get("checks") or {}
    fixed = [cid for cid, st in checks.items() if before.get(cid) in ("fail", "warn") and st == "pass"]
    new = [cid for cid, st in checks.items() if before.get(cid) == "pass" and st in ("fail", "warn")]
    still = [cid for cid, st in checks.items() if before.get(cid) in ("fail", "warn") and st in ("fail", "warn")]
    return {"fixed": fixed, "new": new, "still": still}


def run(clients_path: str, out: str, limit: int = 0, progress=None) -> Dict[str, object]:
    clients = _clients(clients_path)
    if limit:
        clients = clients[:limit]
    os.makedirs(out, exist_ok=True)
    history = _load_history(out)
    rows = []
    for i, c in enumerate(clients, 1):
        if progress:
            progress(f"[{i}/{len(clients)}] {c['domain']}")
        prev = history.get(c["domain"])
        try:
            report, paths = audit_domain(c["domain"], out=out, pdf=True, progress=None)
        except Exception as exc:
            rows.append({**c, "score": "", "delta": "", "fixed": "", "new": "", "error": str(exc)[:120]})
            continue
        checks = {x.id: x.status for x in report.checks}
        diff = _diff(prev, checks)
        delta = "" if not prev else round(report.overall - float(prev.get("overall") or 0), 1)
        history[c["domain"]] = {"date": report.started_at, "overall": report.overall, "checks": checks}
        _save_history(out, history)

        subject = f"{c['company'] or c['domain']} email security — {report.overall:.0f}/100"
        body = [f"Hi,", "", f"The latest check for {c['domain']} is {report.overall:.0f}/100 ({report.grade})."]
        if prev:
            body.append(f"Previous score: {float(prev.get('overall') or 0):.0f} ({delta:+.1f} points).")
        if diff["fixed"]:
            body.append(f"Fixed since last time ({len(diff['fixed'])}): " + ", ".join(diff["fixed"][:6]))
        if diff["new"]:
            body.append(f"New issues ({len(diff['new'])}): " + ", ".join(diff["new"][:6]))
        if diff["still"]:
            body.append(f"Still open ({len(diff['still'])}). The full report lists every record to fix.")
        body += ["", "The report and DNS fix pack are attached.", "", BRAND.name, BRAND.email]
        text = "\n".join(body)
        ddir = os.path.join(out, "drafts")
        os.makedirs(ddir, exist_ok=True)
        safe = c["domain"].replace("/", "_")
        with open(os.path.join(ddir, f"{safe}.txt"), "w", encoding="utf-8") as fh:
            fh.write(f"To: {c['email']}\nSubject: {subject}\n\n{text}")
        msg = EmailMessage()
        msg["To"] = c["email"]
        msg["From"] = f"{BRAND.name} <{BRAND.email}>"
        msg["Subject"] = subject
        msg.set_content(text)
        with open(os.path.join(ddir, f"{safe}.eml"), "wb") as fh:
            fh.write(msg.as_bytes())
        rows.append({**c, "score": report.overall, "grade": report.grade, "delta": delta,
                     "fixed": len(diff["fixed"]), "new": len(diff["new"]),
                     "still": len(diff["still"]), "report": paths.get("pdf") or paths.get("html"),
                     "draft": os.path.join(ddir, f"{safe}.txt"), "error": ""})
    _summary(out, rows)
    return {"rows": rows, "summary": os.path.join(out, "monitor-summary.csv"),
            "markdown": os.path.join(out, "monitor-summary.md")}


def _summary(out: str, rows: List[dict]) -> None:
    fields = ["domain", "company", "email", "score", "grade", "delta", "fixed", "new", "still", "report", "draft", "error"]
    with open(os.path.join(out, "monitor-summary.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})
    lines = ["# MailHealth monitoring", "", "| Domain | Score | Delta | Fixed | New |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r.get('domain')} | {r.get('score','')} | {r.get('delta','')} | {r.get('fixed','')} | {r.get('new','')} |")
    with open(os.path.join(out, "monitor-summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
