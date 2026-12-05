"""Data models shared across AuditLift."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

STATUS_SCORE = {"pass": 100.0, "warn": 55.0, "fail": 0.0, "info": 100.0}
STATUS_LABEL = {"pass": "Pass", "warn": "Warning", "fail": "Fail", "info": "Info"}


@dataclass
class Fetched:
    """A single HTTP fetch result."""

    url: str
    final_url: str = ""
    status: int = 0
    headers: Dict[str, str] = field(default_factory=dict)
    body: bytes = b""
    text: str = ""
    elapsed_ms: int = 0
    ttfb_ms: int = 0
    redirects: List[str] = field(default_factory=list)
    error: str = ""
    size: int = 0

    @property
    def ok(self) -> bool:
        return self.status and 200 <= self.status < 400 and not self.error

    @property
    def content_type(self) -> str:
        return (self.headers.get("content-type") or "").lower()


@dataclass
class Image:
    src: str
    alt: Optional[str] = None
    width: Optional[str] = None
    height: Optional[str] = None
    loading: Optional[str] = None
    srcset: bool = False
    is_bg: bool = False
    in_link: bool = False


@dataclass
class Link:
    href: str
    text: str = ""
    rel: str = ""
    internal: bool = False
    is_asset: bool = False
    in_nav: bool = False


@dataclass
class Page:
    url: str
    final_url: str = ""
    status: int = 0
    headers: Dict[str, str] = field(default_factory=dict)
    html: str = ""
    text: str = ""
    title: str = ""
    meta_description: str = ""
    meta_keywords: str = ""
    h1: List[str] = field(default_factory=list)
    h2: List[str] = field(default_factory=list)
    h3: List[str] = field(default_factory=list)
    lang: str = ""
    dir: str = ""
    canonical: str = ""
    robots_meta: str = ""
    viewport: str = ""
    og: Dict[str, str] = field(default_factory=dict)
    twitter: Dict[str, str] = field(default_factory=dict)
    jsonld: List[Any] = field(default_factory=list)
    jsonld_types: List[str] = field(default_factory=list)
    links: List[Link] = field(default_factory=list)
    images: List[Image] = field(default_factory=list)
    scripts: List[Dict[str, str]] = field(default_factory=list)
    stylesheets: List[str] = field(default_factory=list)
    iframes: List[Dict[str, str]] = field(default_factory=list)
    forms: int = 0
    word_count: int = 0
    text_ratio: float = 0.0
    has_main: bool = False
    has_article: bool = False
    has_header_tag: bool = False
    has_footer_tag: bool = False
    has_nav_tag: bool = False
    has_faq_markers: bool = False
    has_tldr: bool = False
    has_author: bool = False
    published: str = ""
    modified: str = ""
    time_to_first_byte_ms: int = 0
    total_ms: int = 0
    html_bytes: int = 0
    error: str = ""
    depth: int = 0
    internal_link_count: int = 0
    external_link_count: int = 0
    phones: List[str] = field(default_factory=list)
    emails: List[str] = field(default_factory=list)
    trackers: List[str] = field(default_factory=list)
    cmp_detected: bool = False
    hreflang: List[Dict[str, str]] = field(default_factory=list)
    schema_errors: List[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300 and not self.error


@dataclass
class Check:
    id: str
    category: str
    title: str
    status: str
    weight: float = 1.0
    evidence: str = ""
    why: str = ""
    fix: str = ""
    impact: int = 3
    effort: int = 2
    snippet: str = ""
    docs: str = ""
    details: List[str] = field(default_factory=list)

    @property
    def score(self) -> float:
        return STATUS_SCORE.get(self.status, 100.0)

    @property
    def priority(self) -> int:
        """Impact-heavy, effort-light actions rank first (1..25)."""
        return int(round(self.impact * 5 - self.effort * 2 + (5 if self.status == "fail" else 0)))


@dataclass
class CategoryScore:
    key: str
    name: str
    weight: float
    score: float
    benchmark: float
    checks: List[Check] = field(default_factory=list)

    @property
    def delta(self) -> float:
        return round(self.score - self.benchmark, 1)

    @property
    def grade(self) -> str:
        return grade_for(self.score)


def grade_for(score: float) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    if score >= 45:
        return "E"
    return "F"


@dataclass
class AuditResult:
    target: str
    final_url: str
    started_at: str
    duration_s: float
    pages: List[Page] = field(default_factory=list)
    checks: List[Check] = field(default_factory=list)
    categories: List[CategoryScore] = field(default_factory=list)
    overall: float = 0.0
    grade: str = "F"
    benchmarks: Dict[str, float] = field(default_factory=dict)
    tech: List[str] = field(default_factory=list)
    dns: Dict[str, Any] = field(default_factory=dict)
    tls: Dict[str, Any] = field(default_factory=dict)
    robots: str = ""
    robots_ai: Dict[str, str] = field(default_factory=dict)
    sitemap_urls: List[str] = field(default_factory=list)
    llms_txt: str = ""
    security_txt: bool = False
    broken_links: List[Dict[str, str]] = field(default_factory=list)
    resources: Dict[str, Any] = field(default_factory=dict)
    page_count: int = 0
    request_count: int = 0
    warnings: List[str] = field(default_factory=list)
    meta: Dict[str, Any] = field(default_factory=dict)

    @property
    def quick_wins(self) -> List[Check]:
        return sorted(
            [c for c in self.checks if c.status in ("fail", "warn")],
            key=lambda c: (-c.priority, c.effort, -c.impact),
        )

    def category(self, key: str) -> Optional[CategoryScore]:
        for c in self.categories:
            if c.key == key:
                return c
        return None

    def checks_by_category(self, key: str) -> List[Check]:
        return [c for c in self.checks if c.category == key]
