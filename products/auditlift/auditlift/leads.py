"""Lead discovery from OpenStreetMap (ODbL) + optional website enrichment."""
from __future__ import annotations

import csv
import json
import os
import re
import time
import urllib.parse
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional

import requests

from .net import Fetcher, registrable_domain

NOMINATIM = "https://nominatim.openstreetmap.org/search"
OVERPASS_ENDPOINTS = [
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
UA = "AuditLift/1.0 (local business research; https://github.com/auditlift)"

CATEGORIES: Dict[str, List[tuple]] = {
    "dentist": [("amenity", "dentist"), ("healthcare", "dentist")],
    "doctor": [("amenity", "doctors"), ("amenity", "clinic"), ("healthcare", "doctor")],
    "veterinary": [("amenity", "veterinary")],
    "restaurant": [("amenity", "restaurant")],
    "cafe": [("amenity", "cafe")],
    "bakery": [("shop", "bakery")],
    "bar": [("amenity", "bar"), ("amenity", "pub")],
    "hotel": [("tourism", "hotel"), ("tourism", "guest_house")],
    "plumber": [("craft", "plumber")],
    "electrician": [("craft", "electrician")],
    "builder": [("craft", "builder"), ("craft", "carpenter")],
    "hairdresser": [("shop", "hairdresser"), ("shop", "beauty")],
    "gym": [("leisure", "fitness_centre"), ("leisure", "sports_centre")],
    "lawyer": [("office", "lawyer")],
    "accountant": [("office", "accountant")],
    "real_estate": [("office", "estate_agent")],
    "car_repair": [("shop", "car_repair")],
    "car_dealer": [("shop", "car")],
    "photographer": [("craft", "photographer")],
    "florist": [("shop", "florist")],
    "cleaning": [("craft", "cleaning"), ("shop", "dry_cleaning")],
    "it": [("office", "it")],
    "marketing": [("office", "advertising_agency"), ("office", "marketing")],
    "architect": [("office", "architect")],
    "travel": [("shop", "travel_agency")],
    "furniture": [("shop", "furniture")],
    "clothing": [("shop", "clothes")],
    "fitness": [("leisure", "fitness_centre")],
    "school": [("amenity", "school"), ("amenity", "language_school")],
    "kindergarten": [("amenity", "kindergarten")],
}


@dataclass
class Lead:
    name: str
    category: str
    website: str
    phone: str = ""
    email: str = ""
    street: str = ""
    city: str = ""
    postcode: str = ""
    country: str = ""
    lat: float = 0.0
    lon: float = 0.0
    osm: str = ""
    opening_hours: str = ""
    title: str = ""
    score: Optional[float] = None
    tech: str = ""
    notes: str = ""

    def key(self) -> str:
        return (self.website or self.name).lower().rstrip("/")


def geocode(place: str) -> Optional[dict]:
    try:
        r = requests.get(
            NOMINATIM,
            params={"q": place, "format": "json", "limit": 1, "addressdetails": 1},
            headers={"User-Agent": UA, "Accept": "application/json"},
            timeout=30,
        )
        data = r.json()
        return data[0] if data else None
    except Exception:
        return None


def _area(item: dict) -> tuple:
    """Return (lat, lon) centre and a radius in metres that covers the result."""
    lat, lon = float(item["lat"]), float(item["lon"])
    bb = item.get("boundingbox") or []
    radius = 12000
    if len(bb) == 4:
        south, north, west, east = [float(v) for v in bb]
        lat = (south + north) / 2
        lon = (west + east) / 2
        # rough radius from the larger span, capped to keep queries cheap
        span = max(abs(north - south) * 111_000, abs(east - west) * 78_000) / 2
        radius = int(min(max(span, 3000), 25_000))
    return lat, lon, radius


def _overpass(filters: List[tuple], lat: float, lon: float, radius: int = 12000,
              limit: int = 200, timeout: int = 90) -> Optional[dict]:
    clause = f"(around:{radius},{lat:.5f},{lon:.5f})"
    parts = [f'nwr["{k}"="{v}"]{clause};' for k, v in filters]
    q = f"[out:json][timeout:{min(120, timeout)}];\n(\n  " + "\n  ".join(parts) + f"\n);\nout center tags {limit};"
    errors = []
    for attempt in range(2):
        for endpoint in OVERPASS_ENDPOINTS:
            try:
                r = requests.post(
                    endpoint,
                    data={"data": q},
                    headers={"User-Agent": UA, "Accept": "application/json"},
                    timeout=timeout + 30,
                )
                body = r.text.lstrip()
                if r.status_code == 200 and body.startswith("{"):
                    return r.json()
                errors.append(f"{endpoint.split('/')[2]}: HTTP {r.status_code}")
            except Exception as exc:
                errors.append(f"{endpoint.split('/')[2]}: {type(exc).__name__}")
        time.sleep(1.5)
    raise RuntimeError("Overpass is busy or unreachable (" + "; ".join(errors[:4]) + "). Try again in a minute or use --radius.")


def _tag(tags: dict, *names: str) -> str:
    for n in names:
        v = tags.get(n)
        if v:
            return str(v).strip()
    return ""


def find(place: str, category: str = "dentist", limit: int = 100, require_website: bool = True) -> List[Lead]:
    item = geocode(place)
    if not item:
        raise RuntimeError(f"Could not geocode “{place}”.")
    filters = CATEGORIES.get(category.lower())
    if not filters:
        if "=" in category:
            k, v = category.split("=", 1)
            filters = [(k, v)]
        else:
            raise RuntimeError(f"Unknown category “{category}”. Known: {', '.join(sorted(CATEGORIES))}")
    lat, lon, radius = _area(item)
    data = _overpass(filters, lat, lon, radius=radius, limit=max(limit * 5, 120))
    leads: Dict[str, Lead] = {}
    for el in data.get("elements", []):
        tags = el.get("tags") or {}
        name = _tag(tags, "name", "operator", "brand")
        if not name:
            continue
        site = _tag(tags, "website", "contact:website", "url")
        if require_website and not site:
            continue
        if site and not re.match(r"^https?://", site):
            site = "https://" + site
        addr = " ".join(
            filter(None, [_tag(tags, "addr:street"), _tag(tags, "addr:housenumber")])
        )
        lead = Lead(
            name=name,
            category=category,
            website=site,
            phone=_tag(tags, "phone", "contact:phone", "contact:mobile"),
            email=_tag(tags, "email", "contact:email"),
            street=addr,
            city=_tag(tags, "addr:city") or (item.get("address", {}).get("city") or item.get("name", "")),
            postcode=_tag(tags, "addr:postcode"),
            country=_tag(tags, "addr:country"),
            lat=float(el.get("lat") or (el.get("center") or {}).get("lat") or 0),
            lon=float(el.get("lon") or (el.get("center") or {}).get("lon") or 0),
            osm=f"{el.get('type')}/{el.get('id')}",
            opening_hours=_tag(tags, "opening_hours"),
        )
        leads.setdefault(lead.key(), lead)
    return list(leads.values())[:limit]


def enrich(leads: List[Lead], limit: int = 30, delay: float = 0.4) -> List[Lead]:
    fetcher = Fetcher(UA, timeout=12, delay=delay)
    for lead in leads[:limit]:
        if not lead.website:
            continue
        try:
            res = fetcher.get(lead.website, max_bytes=900_000, allow_robots=True)
            if not res.ok or "html" not in (res.content_type or "html"):
                continue
            from .extract import extract_page

            page = extract_page(res)
            lead.title = page.title[:160]
            if not lead.email and page.emails:
                lead.email = page.emails[0]
            if not lead.phone and page.phones:
                lead.phone = page.phones[0]
            lead.tech = ", ".join([t for t in _tech_hints(page.html, res.headers)][:5])
            lead.notes = f"{page.word_count} words"
        except Exception:
            continue
    return leads


def _tech_hints(html: str, headers: Dict[str, str]) -> List[str]:
    blob = (html or "")[:200_000].lower()
    out = []
    if "wp-content" in blob or "wp-includes" in blob:
        out.append("WordPress")
    if "wixstatic" in blob:
        out.append("Wix")
    if "cdn.shopify" in blob:
        out.append("Shopify")
    if "tildacdn" in blob:
        out.append("Tilda")
    if "webflow" in blob:
        out.append("Webflow")
    if "bitrix" in blob:
        out.append("Bitrix")
    if headers.get("server"):
        out.append(headers["server"][:20])
    return out


def save(leads: List[Lead], outdir: str, name: str) -> Dict[str, str]:
    os.makedirs(outdir, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M")
    base = os.path.join(outdir, f"{name}-{stamp}")
    csv_path = base + ".csv"
    json_path = base + ".json"
    fields = list(asdict(leads[0]).keys()) if leads else ["name"]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for lead in leads:
            w.writerow(asdict(lead))
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump([asdict(l) for l in leads], fh, indent=2, ensure_ascii=False)
    note = os.path.join(outdir, "README-DATA.txt")
    if not os.path.exists(note):
        with open(note, "w", encoding="utf-8") as fh:
            fh.write(
                "Lead data\n=========\n\n"
                "Business locations and contact details are derived from OpenStreetMap,\n"
                "© OpenStreetMap contributors, licensed under ODbL 1.0.\n"
                "https://www.openstreetmap.org/copyright\n\n"
                "Use this data for relevant business-to-business outreach only. Include your\n"
                "identity and an opt-out, honour opt-outs immediately, and follow GDPR/CAN-SPAM\n"
                "or your local equivalent. Do not resell or publish the raw contact list.\n"
            )
    return {"csv": csv_path, "json": json_path}


def load(path: str) -> List[Lead]:
    with open(path, "r", encoding="utf-8") as fh:
        if path.endswith(".json"):
            rows = json.load(fh)
        else:
            rows = list(csv.DictReader(fh))
    return [Lead(**{k: v for k, v in row.items() if k in Lead.__annotations__}) for row in rows]
