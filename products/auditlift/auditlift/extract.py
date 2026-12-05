"""HTML extraction into structured Page objects."""
from __future__ import annotations

import json
import re
import urllib.parse
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup

from .models import Image, Link, Page
from .net import is_asset, normalize_url, registrable_domain

TRACKER_SIGNATURES = {
    "Google Analytics 4": ["googletagmanager.com/gtag/js", "gtag(", "ga4", "google-analytics.com"],
    "Google Tag Manager": ["googletagmanager.com/gtm.js", "gtm-"],
    "Google Ads": ["googleadservices.com", "googlesyndication.com", "aw-"],
    "Meta Pixel": ["connect.facebook.net", "fbq(", "facebook.com/tr"],
    "Hotjar": ["static.hotjar.com", "hj("],
    "Microsoft Clarity": ["clarity.ms"],
    "LinkedIn Insight": ["snap.licdn.com", "linkedin.com/px"],
    "TikTok Pixel": ["analytics.tiktok.com"],
    "Pinterest Tag": ["ct.pinterest.com"],
    "Twitter/X Pixel": ["static.ads-twitter.com", "twq("],
    "HubSpot": ["js.hs-scripts.com", "hs-analytics"],
    "Segment": ["cdn.segment.com", "analytics.js"],
    "Mixpanel": ["cdn.mxpnl.com"],
    "Matomo": ["matomo.js", "piwik.js"],
    "Plausible": ["plausible.io/js"],
    "Fathom": ["cdn.usefathom.com"],
    "Yandex Metrica": ["mc.yandex.ru/metrika", "ym("],
    "VK Pixel": ["vk.com/rtrg", "top-fwz1.mail.ru"],
    "Criteo": ["static.criteo.net"],
    "Taboola": ["cdn.taboola.com"],
    "Outbrain": ["outbrain.com/outbrain.js"],
    "Intercom": ["widget.intercom.io", "intercomsettings"],
    "Drift": ["js.driftt.com"],
    "Tawk.to": ["embed.tawk.to"],
    "Crisp": ["client.crisp.chat"],
}

CMP_SIGNATURES = [
    "cookiebot", "onetrust", "cookielaw.org", "quantcast", "didomi", "usercentrics",
    "tarteaucitron", "osano", "klaro", "cookieyes", "complianz", "borlabs", "iubenda",
    "cookieconsent", "consentmanager", "sourcepoint", "trustarc", "gdpr-consent",
    "cookie-notice", "cmplz", "borlabs-cookie",
]

BENCHMARK_NOISE = re.compile(
    r"(lorem ipsum|coming soon|under construction|domain (is )?for sale|parked domain|"
    r"buy this domain|default web page|welcome to nginx|apache2 ubuntu default)",
    re.I,
)


def soup_of(html: str) -> BeautifulSoup:
    try:
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "")).strip()


def text_of(node: Any) -> str:
    try:
        return clean_text(node.get_text(" ", strip=True))
    except Exception:
        return ""


def extract_page(fetched, depth: int = 0) -> Page:
    page = Page(
        url=fetched.url,
        final_url=fetched.final_url or fetched.url,
        status=fetched.status,
        headers=fetched.headers,
        html=fetched.text or "",
        time_to_first_byte_ms=fetched.ttfb_ms,
        total_ms=fetched.elapsed_ms,
        html_bytes=fetched.size,
        error=fetched.error,
    )
    if not page.html:
        return page
    soup = soup_of(page.html)
    page.title = text_of(soup.title) if soup.title else ""
    html_tag = soup.find("html")
    if html_tag:
        page.lang = (html_tag.get("lang") or "").strip()
        page.dir = (html_tag.get("dir") or "").strip()

    for meta in soup.find_all("meta"):
        name = (meta.get("name") or meta.get("property") or "").strip().lower()
        content = (meta.get("content") or "").strip()
        if not name:
            continue
        if name == "description":
            page.meta_description = content
        elif name == "keywords":
            page.meta_keywords = content
        elif name == "robots":
            page.robots_meta = content.lower()
        elif name == "viewport":
            page.viewport = content
        elif name == "author":
            page.has_author = True
        elif name.startswith("og:"):
            page.og[name[3:]] = content
        elif name.startswith("twitter:"):
            page.twitter[name[8:]] = content
        elif name in ("article:published_time", "date", "pubdate"):
            page.published = content
        elif name in ("article:modified_time", "last-modified"):
            page.modified = content

    for level, bucket in (("h1", page.h1), ("h2", page.h2), ("h3", page.h3)):
        for h in soup.find_all(level):
            t = text_of(h)
            if t:
                bucket.append(t)

    for link in soup.find_all("link"):
        rels = [r.lower() for r in (link.get("rel") or [])]
        href = link.get("href") or ""
        if "canonical" in rels:
            page.canonical = href
        elif "stylesheet" in rels and href:
            page.stylesheets.append(href)
        elif "alternate" in rels and link.get("hreflang"):
            page.hreflang.append({"hreflang": link.get("hreflang", ""), "href": href})
        elif "alternate" in rels and "rss" in (link.get("type") or ""):
            page.hreflang.append({"hreflang": "rss", "href": href})

    base_host = registrable_domain(urllib.parse.urlsplit(page.final_url).netloc)
    for a in soup.find_all("a", href=True):
        raw = a.get("href", "")
        href = normalize_url(raw, page.final_url)
        if not href:
            continue
        host = registrable_domain(urllib.parse.urlsplit(href).netloc)
        internal = host == base_host
        link = Link(
            href=href,
            text=text_of(a)[:160],
            rel=(a.get("rel") or [""])[0] if a.get("rel") else "",
            internal=internal,
            is_asset=is_asset(href),
            in_nav=bool(a.find_parent(["nav", "header"])),
        )
        page.links.append(link)

    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src") or img.get("data-lazy-src") or ""
        page.images.append(
            Image(
                src=src,
                alt=img.get("alt"),
                width=img.get("width"),
                height=img.get("height"),
                loading=img.get("loading"),
                srcset=bool(img.get("srcset")),
                in_link=bool(img.find_parent("a")),
            )
        )

    for script in soup.find_all("script"):
        src = script.get("src") or ""
        inline = "" if src else (script.string or "")
        page.scripts.append(
            {
                "src": src,
                "async": "1" if script.has_attr("async") else "",
                "defer": "1" if script.has_attr("defer") else "",
                "type": (script.get("type") or "").lower(),
                "inline_len": str(len(inline)),
                "in_head": "1" if script.find_parent("head") else "",
            }
        )
        stype = (script.get("type") or "").lower()
        if stype == "application/ld+json":
            raw = script.string or script.get_text() or ""
            if raw.strip():
                try:
                    data = json.loads(raw)
                    page.jsonld.append(data)
                    for t in jsonld_types(data):
                        if t not in page.jsonld_types:
                            page.jsonld_types.append(t)
                except Exception as exc:
                    page.schema_errors.append(str(exc)[:120])

    for iframe in soup.find_all("iframe"):
        page.iframes.append({"src": iframe.get("src") or "", "title": iframe.get("title") or ""})

    page.forms = len(soup.find_all("form"))

    body = soup.body or soup
    for bad in body.find_all(["script", "style", "svg", "noscript", "template"]):
        bad.decompose()
    page.text = clean_text(body.get_text(" ", strip=True))
    page.word_count = len(re.findall(r"[\w\u0400-\u04FF'’-]+", page.text))
    page.text_ratio = (len(page.text) / max(1, len(page.html))) if page.html else 0.0

    page.has_main = bool(soup.find("main"))
    page.has_article = bool(soup.find("article"))
    page.has_header_tag = bool(soup.find("header"))
    page.has_footer_tag = bool(soup.find("footer"))
    page.has_nav_tag = bool(soup.find("nav"))

    low = page.text.lower()
    page.has_faq_markers = bool(
        re.search(
            r"\b(faq|frequently asked|questions? (and|&) answers?|q\s*[:.]\s|"
            r"najcz[eę]ściej zadawane|pytania i odpowiedzi|cz[eę]sto zadawane|"
            r"fragen (und|&) antworten|preguntas frecuentes|"
            r"вопросы и ответы|частые вопросы|часто задаваемые)\b",
            low,
        )
        or re.search(r"\?\s*(?:$|[A-Z])", page.text)
    )
    page.has_tldr = bool(
        re.search(r"\b(tl;?dr|in short|key takeaways|at a glance|summary:)", low)
    )
    if not page.has_author:
        page.has_author = bool(
            soup.find(attrs={"rel": "author"})
            or soup.find(class_=re.compile(r"author|byline", re.I))
            or re.search(r"\b(written by|author:|reviewed by)\b", low)
        )
    if not page.published:
        t = soup.find("time")
        if t:
            page.published = t.get("datetime") or text_of(t)
    if not page.modified:
        for sc in page.jsonld:
            d = find_key(sc, "dateModified")
            if d:
                page.modified = str(d)[:40]
                break

    page.phones = list(dict.fromkeys(re.findall(r"tel:([+\d()\-\s.]{6,25})", page.html)))[:5]
    if not page.phones:
        page.phones = list(
            dict.fromkeys(re.findall(r"(?<!\d)(\+\d[\d\s().\-]{7,18}\d)(?!\d)", page.html))
        )[:5]
    page.emails = list(dict.fromkeys(re.findall(r"mailto:([^\"'?>\s]+)", page.html)))[:5]
    if not page.emails:
        page.emails = list(
            dict.fromkeys(
                re.findall(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", page.html)
            )
        )[:5]

    blob = page.html.lower()
    for label, sigs in TRACKER_SIGNATURES.items():
        if any(s.lower() in blob for s in sigs):
            page.trackers.append(label)
    page.cmp_detected = any(s in blob for s in CMP_SIGNATURES)

    page.internal_link_count = len([l for l in page.links if l.internal and not l.is_asset])
    page.external_link_count = len([l for l in page.links if not l.internal and not l.is_asset])
    return page


def jsonld_types(data: Any) -> List[str]:
    out: List[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            t = node.get("@type")
            if isinstance(t, str):
                out.append(t)
            elif isinstance(t, list):
                out.extend([str(x) for x in t])
            if "@graph" in node:
                walk(node["@graph"])
            for v in node.values():
                if isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(data)
    return out


def find_key(data: Any, key: str) -> Any:
    if isinstance(data, dict):
        if key in data:
            return data[key]
        for v in data.values():
            r = find_key(v, key)
            if r is not None:
                return r
    elif isinstance(data, list):
        for v in data:
            r = find_key(v, key)
            if r is not None:
                return r
    return None


def detect_tech(headers: Dict[str, str], html: str, final_url: str) -> List[str]:
    tech: List[str] = []
    server = headers.get("server", "")
    powered = headers.get("x-powered-by", "")
    blob = html[:400_000].lower()
    if server:
        tech.append(f"Server: {server[:40]}")
    if powered:
        tech.append(f"X-Powered-By: {powered[:40]}")
    signals = [
        ("WordPress", ["wp-content", "wp-includes", "wp-json"]),
        ("Shopify", ["cdn.shopify.com", "shopify.theme"]),
        ("Wix", ["wixstatic.com", "wix.com"]),
        ("Squarespace", ["squarespace.com", "static1.squarespace"]),
        ("Webflow", ["webflow.js", "data-wf-page"]),
        ("Tilda", ["tildacdn.com", "tilda.ws"]),
        ("Bitrix", ["bitrix/admin", "bitrix/js"]),
        ("Joomla", ["/media/jui/", "joomla"]),
        ("Drupal", ["drupal.org", "sites/default/files"]),
        ("Ghost", ["ghost/api", "content/images"]),
        ("HubSpot CMS", ["hs-scripts.com", "hubspot"]),
        ("Framer", ["framer.com", "framerusercontent"]),
        ("Carrd", ["carrd.co"]),
        ("ModX", ["modx"]),
        ("OpenCart", ["opencart"]),
        ("WooCommerce", ["woocommerce"]),
        ("Magento", ["magento", "mage/cookies"]),
        ("PrestaShop", ["prestashop"]),
        ("Next.js", ["__next", "_next/static"]),
        ("Nuxt", ["__nuxt", "_nuxt/"]),
        ("React", ["react", "data-reactroot"]),
        ("Vue", ["vue.js", "data-v-"]),
        ("Angular", ["ng-version", "angular"]),
        ("Astro", ["astro-island"]),
        ("SvelteKit", ["sveltekit", "__svelte"]),
        ("Gatsby", ["gatsby"]),
        ("Cloudflare", ["cloudflare"]),
        ("Elementor", ["elementor"]),
        ("Divi", ["et_pb_"]),
        ("Bootstrap", ["bootstrap.min.css", "bootstrap.css"]),
        ("Tailwind", ["tailwind"]),
        ("jQuery", ["jquery"]),
        ("Google Fonts", ["fonts.googleapis.com"]),
        ("Font Awesome", ["font-awesome", "fontawesome"]),
    ]
    for name, sigs in signals:
        if any(s in blob for s in sigs):
            tech.append(name)
    if headers.get("cf-ray"):
        tech.append("Cloudflare CDN")
    if headers.get("x-vercel-id"):
        tech.append("Vercel")
    if headers.get("x-nf-request-id"):
        tech.append("Netlify")
    if headers.get("x-github-request-id"):
        tech.append("GitHub Pages")
    if "alt-svc" in headers and "h3" in headers.get("alt-svc", ""):
        tech.append("HTTP/3")
    return list(dict.fromkeys(tech))


def is_placeholder(html: str) -> bool:
    return bool(BENCHMARK_NOISE.search(html[:50_000]))
