#!/usr/bin/env python3
"""Compose marketplace gig images (1280×769) from report page screenshots."""
from __future__ import annotations

import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "landing", "assets")
OUT = os.path.join(ROOT, "sales", "gig-images")

FONT_BOLD = "/usr/share/fonts/truetype/lato/Lato-Bold.ttf"
FONT_BLACK = "/usr/share/fonts/truetype/lato/Lato-Black.ttf"
FONT_REG = "/usr/share/fonts/truetype/lato/Lato-Regular.ttf"


def font(path: str, size: int):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def gradient(size, top=(11, 27, 51), bottom=(27, 62, 120)):
    w, h = size
    im = Image.new("RGB", size, top)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return im


def shadowed(page_path: str, target_h: int = 720) -> Image.Image:
    page = Image.open(page_path).convert("RGB")
    ratio = target_h / page.height
    page = page.resize((int(page.width * ratio), target_h), Image.LANCZOS)
    pad = 24
    canvas = Image.new("RGBA", (page.width + pad * 2, page.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([pad, pad, pad + page.width, pad + page.height], radius=8, fill=(0, 0, 0, 120))
    from PIL import ImageFilter

    sh = sh.filter(ImageFilter.GaussianBlur(14))
    canvas.alpha_composite(sh)
    canvas.paste(page, (pad, pad))
    return canvas


def compose(bg_title: str, kicker: str, bullets: list[str], page: str, out: str, accent: str = "#1F5EFF"):
    W, H = 1280, 769
    im = gradient((W, H))
    d = ImageDraw.Draw(im)
    # accent bar
    d.rectangle([0, 0, 10, H], fill=accent)
    # page mockup on the left
    mock = shadowed(os.path.join(ASSETS, page), target_h=690)
    im.paste(mock, (-40, 40), mock)
    # text on the right
    x = 640
    d.text((x, 96), kicker.upper(), font=font(FONT_BOLD, 22), fill=accent)
    y = 132
    for line in bg_title.split("\n"):
        d.text((x, y), line, font=font(FONT_BLACK, 56), fill="#FFFFFF")
        y += 66
    y += 26
    for b in bullets:
        d.ellipse([x, y + 9, x + 12, y + 21], fill=accent)
        d.text((x + 26, y), b, font=font(FONT_REG, 24), fill="#C9D7F2")
        y += 44
    # footer brand
    d.text((x, H - 58), "AuditLift", font=font(FONT_BOLD, 22), fill="#FFFFFF")
    d.text((x + 116, H - 58), "·  104 checks · white-label PDF", font=font(FONT_REG, 20), fill="#8FA9D8")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.convert("RGB").save(out, quality=92)
    return out


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    compose(
        "Why AI assistants\nignore your website",
        "AI visibility audit",
        ["llms.txt + crawler access", "Entity and FAQ schema", "Answer-first content", "Copy-paste fixes"],
        "report-p1.png",
        os.path.join(OUT, "gig-1-ai-visibility.jpg"),
        "#7C9CFF",
    )
    compose(
        "The 104-point\nwebsite teardown",
        "Technical audit",
        ["SEO foundations", "Speed and security", "Accessibility and privacy", "Prioritised roadmap"],
        "report-p3.png",
        os.path.join(OUT, "gig-2-technical.jpg"),
        "#3DDC97",
    )
    compose(
        "White-label audits\nfor your agency",
        "Agency partnership",
        ["Your logo and colours", "24-hour turnaround", "Developer-ready fix pack", "Unlimited reports"],
        "report-p7.png",
        os.path.join(OUT, "gig-3-agency.jpg"),
        "#FFC65C",
    )
    print("Wrote images to", OUT)


if __name__ == "__main__":
    main()
