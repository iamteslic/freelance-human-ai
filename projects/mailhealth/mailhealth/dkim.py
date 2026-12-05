"""DKIM selector and key assessment."""
from __future__ import annotations

import base64
import re
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class DKIMInfo:
    selectors: Dict[str, List[str]] = field(default_factory=dict)
    valid: List[str] = field(default_factory=list)
    weak: List[str] = field(default_factory=list)
    revoked: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    @property
    def present(self) -> bool:
        return bool(self.valid)


def assess(records_by_selector: Dict[str, List[str]]) -> DKIMInfo:
    info = DKIMInfo(selectors=records_by_selector)
    for selector, records in records_by_selector.items():
        for record in records:
            p_match = re.search(r"p\s*=\s*([A-Za-z0-9+/=\s]+)", record)
            key = re.sub(r"\s+", "", p_match.group(1)) if p_match else ""
            if not key:
                info.revoked.append(selector)
                continue
            bits = 0
            try:
                bits = len(base64.b64decode(key + "=" * (-len(key) % 4))) * 8
            except Exception:
                bits = len(key) * 6
            if bits < 1024:
                info.weak.append(selector)
                info.errors.append(f"Selector {selector} uses a key of roughly {bits} bits; use 2048.")
            else:
                info.valid.append(selector)
    info.valid = list(dict.fromkeys(info.valid))
    info.weak = list(dict.fromkeys(info.weak))
    info.revoked = list(dict.fromkeys(info.revoked))
    return info
