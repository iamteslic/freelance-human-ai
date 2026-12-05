"""Embeddable AI-readiness badge (SVG + PNG) — a backlink and upsell asset."""
from __future__ import annotations

import html
import json
import os
from typing import Dict, Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/lato/Lato-Bold.ttf",
    "/usr/share/fonts/truetype/lato/Lato-Semibold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_REGULAR = [
    "/usr/share/fonts/truetype/lato/Lato-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    for path in (FONT_CANDIDATES if bold else FONT_REGULAR):
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _colors(score: float) -> Tuple[str, str]:
    if score >= 80:
        return "#0FA36B", "#E7F8EF"
    if score >= 65:
        return "#1F5EFF", "#EAF0FF"
    if score >= 50:
        return "#E9A23B", "#FDF4E4"
    return "#E5484D", "#FDECEC"


def _grade(score: float) -> str:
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


def make_badge(
    score: float,
    brand_name: str,
    outdir: str,
    label: str = "AI READINESS",
    url: str = "",
) -> Dict[str, str]:
    os.makedirs(outdir, exist_ok=True)
    color, soft = _colors(score)
    grade = _grade(score)
    name = brand_name or "AuditLift"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="300" height="110" viewBox="0 0 300 110" role="img" aria-label="{html.escape(label)} score {score:.0f} out of 100, grade {grade}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0B1B33"/><stop offset="1" stop-color="#16325C"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="298" height="108" rx="14" fill="url(#g)" stroke="{color}" stroke-width="2"/>
  <rect x="0" y="0" width="7" height="110" rx="3" fill="{color}"/>
  <text x="22" y="30" font-family="Lato, DejaVu Sans, Arial, sans-serif" font-size="11" font-weight="700" letter-spacing="1.6" fill="#9DB5E8">{html.escape(label)}</text>
  <text x="22" y="80" font-family="Lato, DejaVu Sans, Arial, sans-serif" font-size="46" font-weight="800" fill="#FFFFFF">{score:.0f}</text>
  <text x="{22 + (62 if score < 100 else 88)}" y="78" font-family="Lato, DejaVu Sans, Arial, sans-serif" font-size="13" fill="#9DB5E8">/100</text>
  <rect x="196" y="30" width="82" height="52" rx="10" fill="{soft}" opacity="0.12"/>
  <text x="237" y="55" text-anchor="middle" font-family="Lato, DejaVu Sans, Arial, sans-serif" font-size="10" font-weight="700" letter-spacing="1" fill="#C9D7F2">GRADE</text>
  <text x="237" y="78" text-anchor="middle" font-family="Lato, DejaVu Sans, Arial, sans-serif" font-size="24" font-weight="800" fill="{color}">{grade}</text>
  <text x="22" y="99" font-family="Lato, DejaVu Sans, Arial, sans-serif" font-size="9" fill="#7E96C2">Audited by {html.escape(name)}</text>
</svg>"""
    svg_path = os.path.join(outdir, "ai-readiness-badge.svg")
    with open(svg_path, "w", encoding="utf-8") as fh:
        fh.write(svg)

    # PNG at 2x for email / social
    scale = 2
    im = Image.new("RGBA", (300 * scale, 110 * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w, h = 300 * scale, 110 * scale
    # rounded background
    d.rounded_rectangle([2, 2, w - 2, h - 2], radius=14 * scale, fill="#0B1B33", outline=color, width=2 * scale)
    d.rounded_rectangle([0, 0, 8 * scale, h], radius=3 * scale, fill=color)
    d.text((22 * scale, 18 * scale), label, font=_font(11 * scale), fill="#9DB5E8")
    big = _font(46 * scale)
    d.text((22 * scale, 34 * scale), f"{score:.0f}", font=big, fill="#FFFFFF")
    d.text(((22 + (62 if score < 100 else 88)) * scale, 52 * scale), "/100", font=_font(13 * scale, False), fill="#9DB5E8")
    d.text((196 * scale, 32 * scale), "GRADE", font=_font(10 * scale), fill="#C9D7F2")
    d.text((228 * scale, 48 * scale), grade, font=_font(24 * scale), fill=color)
    d.text((22 * scale, 90 * scale), f"Audited by {name}"[:38], font=_font(9 * scale, False), fill="#7E96C2")
    png_path = os.path.join(outdir, "ai-readiness-badge.png")
    im.save(png_path)

    snippet = (
        f'<a href="{html.escape(url)}" target="_blank" rel="noopener">\n'
        f'  <img src="ai-readiness-badge.svg" alt="{html.escape(label)}: {score:.0f}/100" width="300" height="110">\n'
        f"</a>"
    )
    snippet_path = os.path.join(outdir, "badge-snippet.html")
    with open(snippet_path, "w", encoding="utf-8") as fh:
        fh.write(snippet)
    return {"svg": svg_path, "png": png_path, "snippet": snippet_path}


def from_report(report_json: str, outdir: str, brand_name: str = "", url: str = "") -> Dict[str, str]:
    with open(report_json, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return make_badge(float(data.get("overall", 0)), brand_name or "AuditLift", outdir, url=url)
