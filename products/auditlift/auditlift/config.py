"""Configuration: audit options and white-label branding."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field, fields
from typing import Any, Dict


DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


@dataclass
class Brand:
    """White-label settings used in reports and the generated landing page."""

    name: str = "AuditLift"
    tagline: str = "Website Health & AI-Readiness Audit"
    color: str = "#1F5EFF"
    ink: str = "#0B1B33"
    accent: str = "#00B894"
    website: str = "https://auditlift.example"
    email: str = "hello@auditlift.example"
    phone: str = ""
    address: str = ""
    cta_title: str = "Want us to fix everything in this report?"
    cta_text: str = (
        "We can implement the priority fixes for you and re-run the audit to prove "
        "the improvement. Reply to this report to book a free 15-minute call."
    )
    cta_url: str = ""
    footer_note: str = "Prepared with AuditLift. Confidential — for the addressee only."
    show_powered_by: bool = True
    locale: str = "en"
    currency: str = "$"

    @classmethod
    def load(cls, path: str | None) -> "Brand":
        if not path:
            return cls()
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in raw.items() if k in known})

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class AuditOptions:
    max_pages: int = 20
    timeout: float = 15.0
    connect_timeout: float = 8.0
    respect_robots: bool = True
    check_external_links: bool = False
    max_links_to_check: int = 30
    max_resource_checks: int = 14
    delay: float = 0.35
    user_agent: str = DEFAULT_UA
    verify_tls: bool = True
    deny_private: bool = False
    include_subdomains: bool = False
    audit_ai: bool = True
    audit_security: bool = True
    audit_a11y: bool = True
    audit_compliance: bool = True
    locale: str = "en"
    currency: str = "$"
    offline: bool = False
    output_dir: str = "reports"
    formats: str = "html,pdf,json"
    pdf: bool = True
    charts: bool = True
    fixpack: bool = True
    company: str = ""
    contact: str = ""
    competitors: list = field(default_factory=list)
    watermark: bool = False
    notes: str = ""

    @classmethod
    def load(cls, path: str | None) -> "AuditOptions":
        if not path:
            return cls()
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in raw.items() if k in known})

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def load_json(path: str | None) -> Dict[str, Any]:
    if not path:
        return {}
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)
