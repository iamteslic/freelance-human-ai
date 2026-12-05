"""Analysis check modules and shared helpers."""
from __future__ import annotations

import re
from typing import Iterable, List, Optional

from ..models import Check, Page


def C(
    cid: str,
    category: str,
    title: str,
    status: str,
    weight: float = 1.0,
    evidence: str = "",
    why: str = "",
    fix: str = "",
    impact: int = 3,
    effort: int = 2,
    snippet: str = "",
    details: Optional[List[str]] = None,
) -> Check:
    return Check(
        id=cid,
        category=category,
        title=title,
        status=status,
        weight=weight,
        evidence=evidence,
        why=why,
        fix=fix,
        impact=impact,
        effort=effort,
        snippet=snippet,
        details=details or [],
    )


def home(site) -> Optional[Page]:
    return site.pages[0] if site.pages else None


def html_pages(site) -> List[Page]:
    return [p for p in site.pages if p.ok]


def pct(part: float, total: float) -> float:
    return round(100.0 * part / total, 1) if total else 0.0


def share(flags: Iterable[bool]) -> float:
    flags = list(flags)
    return pct(sum(1 for f in flags if f), len(flags))


def short(text: str, n: int = 90) -> str:
    text = re.sub(r"\s+", " ", (text or "")).strip()
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def has_text(haystack: str, needles: Iterable[str]) -> bool:
    h = (haystack or "").lower()
    return any(n.lower() in h for n in needles)


def find_pages(site, needles: Iterable[str]) -> List[Page]:
    out = []
    for p in html_pages(site):
        low = (p.url or "").lower()
        if any(n in low for n in needles):
            out.append(p)
    return out


def words(text: str) -> int:
    return len(re.findall(r"[\w\u0400-\u04FF'’-]+", text or ""))
