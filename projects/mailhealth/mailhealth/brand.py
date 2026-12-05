"""White-label brand configuration (brand.json in the project root)."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass


@dataclass
class Brand:
    name: str = "MailHealth"
    tagline: str = "Email deliverability & domain trust"
    color: str = "#0F766E"
    email: str = "hello@mailhealth.example"
    website: str = "https://mailhealth.example"
    phone: str = ""
    address: str = ""
    cta_title: str = "Want these records deployed for you?"
    cta_text: str = ("We publish the SPF, DKIM, DMARC, MTA-STS and TLS-RPT records, verify "
                     "propagation, and re-run the audit to prove the result.")
    footer_note: str = "Prepared by MailHealth. Confidential — for the addressee only."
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
