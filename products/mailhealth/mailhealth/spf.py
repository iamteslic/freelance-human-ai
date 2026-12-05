"""SPF record parsing and validation (RFC 7208 subset)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List

LOOKUP_MECHANISMS = {"include", "a", "mx", "ptr", "exists", "redirect"}


@dataclass
class SPFInfo:
    present: bool = False
    records: List[str] = field(default_factory=list)
    valid: bool = False
    multiple: bool = False
    mechanisms: List[str] = field(default_factory=list)
    lookups: int = 0
    all_qualifier: str = ""
    redirect: str = ""
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def parse(records: List[str]) -> SPFInfo:
    info = SPFInfo(present=bool(records), records=list(records or []))
    if not records:
        return info
    if len(records) > 1:
        info.multiple = True
        info.errors.append("More than one SPF record exists; receivers will treat it as permerror.")
    record = records[0].strip()
    if not record.lower().startswith("v=spf1"):
        info.errors.append("The record does not start with v=spf1.")
        return info
    info.valid = True
    tokens = record.split()[1:]
    for token in tokens:
        info.mechanisms.append(token)
        raw = token
        qualifier = "+"
        if raw and raw[0] in "+-~?":
            qualifier, raw = raw[0], raw[1:]
        name = raw.split(":", 1)[0].split("/", 1)[0].lower()
        if name == "all":
            info.all_qualifier = qualifier
            if qualifier == "+":
                info.errors.append("`+all` authorises every server on the internet to send as this domain.")
        elif name == "redirect":
            info.redirect = raw.split("=", 1)[-1]
            info.lookups += 1
        elif name in LOOKUP_MECHANISMS:
            info.lookups += 1
        elif name == "ip4" or name == "ip6":
            pass
        elif name == "exp":
            pass
        else:
            info.warnings.append(f"Unknown mechanism: {token}")
    if not info.all_qualifier:
        info.warnings.append("No `all` mechanism; the default is `?all` (neutral), which gives receivers no guidance.")
    if info.lookups > 10:
        info.errors.append(f"{info.lookups} DNS lookups; the RFC 7208 limit is 10, so SPF will permerror.")
    elif info.lookups >= 8:
        info.warnings.append(f"{info.lookups} DNS lookups; close to the limit of 10.")
    if info.all_qualifier == "~":
        info.warnings.append("`~all` is softfail; `-all` is stronger once the record is correct.")
    if info.all_qualifier == "?":
        info.warnings.append("`?all` is neutral; use `-all` or `~all`.")
    if (not any(m.lower().startswith(("include:", "ip4:", "ip6:", "a", "mx")) for m in info.mechanisms)
            and info.all_qualifier != "-"):
        info.warnings.append("No sending sources are listed; mail from this domain may fail SPF.")
    return info


def dns_lookup_count(record: str) -> int:
    return parse([record]).lookups
