"""Brand configuration for LeadForge output."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass


@dataclass
class Brand:
    name: str = "LeadForge"
    color: str = "#1F5EFF"
    email: str = "hello@leadforge.example"
    website: str = "https://leadforge.example"
    phone: str = ""
    footer_note: str = ("Prepared by LeadForge from public data. Scores are diagnostics, "
                        "not guarantees. No private data was accessed.")
    show_powered_by: bool = True


def load(path: str = "brand.json") -> Brand:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                raw = json.load(fh)
            known = set(Brand.__dataclass_fields__)
            return Brand(**{k: v for k, v in raw.items() if k in known})
        except Exception:
            pass
    return Brand()


BRAND = load()
