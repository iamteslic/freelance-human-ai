"""Personalised outreach drafts generated from an audit result."""
from __future__ import annotations

import os
import re
from email.message import EmailMessage
from typing import List

from .config import Brand
from .models import AuditResult


def _domain(url: str) -> str:
    return re.sub(r"^https?://", "", url or "").split("/")[0]


def draft_text(lead, result: AuditResult, brand: Brand) -> tuple[str, str]:
    domain = _domain(result.final_url or result.target)
    name = getattr(lead, "name", "") or domain
    first = name.split()[0] if name else "there"
    top = result.quick_wins[:3]
    lines = []
    for i, c in enumerate(top, 1):
        ev = c.evidence.strip()
        if len(ev) > 180:
            ev = ev[:177].rstrip() + "…"
        lines.append(f"{i}. {ev}")
    findings = "\n".join(lines) if lines else "1. A few technical issues worth a look."
    subject = f"{name} — 3 things I noticed on {domain}"
    body = f"""Hi {first},

I was looking at {name} while researching local businesses in the area and ran a quick technical check on {domain}. It scored {result.overall:.0f}/100. Three things stood out:

{findings}

None of this is fatal — most items are fixable in a few hours. I put the full check into a short report; I can send it over with no strings.

Would that be useful?

{getattr(brand, 'name', '')}
{getattr(brand, 'email', '')}{(' · ' + brand.phone) if getattr(brand, 'phone', '') else ''}
{getattr(brand, 'address', '')}

If this isn't relevant, reply "stop" and I won't contact you again.
"""
    return subject, body


def save_draft(lead, result: AuditResult, brand: Brand, outdir: str) -> dict:
    os.makedirs(outdir, exist_ok=True)
    domain = _domain(result.final_url or result.target).replace("/", "_")
    subject, body = draft_text(lead, result, brand)
    txt = os.path.join(outdir, f"{domain}.txt")
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write(f"To: {getattr(lead, 'email', '')}\nSubject: {subject}\n\n{body}")
    eml = os.path.join(outdir, f"{domain}.eml")
    msg = EmailMessage()
    msg["To"] = getattr(lead, "email", "") or ""
    msg["From"] = f"{brand.name} <{brand.email}>"
    msg["Subject"] = subject
    msg.set_content(body)
    with open(eml, "wb") as fh:
        fh.write(msg.as_bytes())
    return {"txt": txt, "eml": eml, "subject": subject}
