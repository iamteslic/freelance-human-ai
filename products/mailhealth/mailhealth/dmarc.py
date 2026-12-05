"""DMARC record parsing and policy assessment."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class DMARCInfo:
    present: bool = False
    records: List[str] = field(default_factory=list)
    valid: bool = False
    multiple: bool = False
    policy: str = ""
    subdomain_policy: str = ""
    pct: int = 100
    rua: List[str] = field(default_factory=list)
    ruf: List[str] = field(default_factory=list)
    adkim: str = "r"
    aspf: str = "r"
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    tags: Dict[str, str] = field(default_factory=dict)


def parse(records: List[str]) -> DMARCInfo:
    info = DMARCInfo(present=bool(records), records=list(records or []))
    if not records:
        return info
    if len(records) > 1:
        info.multiple = True
        info.errors.append("More than one DMARC record exists; receivers will ignore the policy.")
    record = records[0].strip()
    if not record.lower().startswith("v=dmarc1"):
        info.errors.append("The record does not start with v=DMARC1.")
        return info
    info.valid = True
    for part in record.split(";"):
        if "=" not in part:
            continue
        key, value = part.split("=", 1)
        key, value = key.strip().lower(), value.strip()
        info.tags[key] = value
    info.policy = info.tags.get("p", "").lower()
    info.subdomain_policy = info.tags.get("sp", "").lower()
    info.adkim = info.tags.get("adkim", "r").lower()
    info.aspf = info.tags.get("aspf", "r").lower()
    try:
        info.pct = int(info.tags.get("pct", "100"))
    except ValueError:
        info.pct = 100
        info.warnings.append("pct is not an integer; defaulting to 100.")
    info.rua = [x.strip() for x in info.tags.get("rua", "").split(",") if x.strip()]
    info.ruf = [x.strip() for x in info.tags.get("ruf", "").split(",") if x.strip()]
    if info.policy not in ("none", "quarantine", "reject"):
        info.errors.append("p is missing or invalid (expected none, quarantine or reject).")
    if info.policy == "none":
        info.warnings.append("p=none only monitors; it does not stop spoofing.")
    if info.pct < 100:
        info.warnings.append(f"pct={info.pct}; only part of the mail is subject to the policy.")
    if not info.rua:
        info.warnings.append("No rua= reporting address; you will not see authentication failures.")
    if info.adkim == "r" and info.aspf == "r":
        info.warnings.append("Relaxed alignment (adkim=r, aspf=r) is fine, but strict alignment is stronger for brand domains.")
    if info.subdomain_policy in ("none", "") and info.policy in ("quarantine", "reject"):
        info.warnings.append("No sp= policy; subdomains inherit p, but an explicit sp= is clearer.")
    return info
