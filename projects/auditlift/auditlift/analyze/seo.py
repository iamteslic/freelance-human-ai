"""Technical SEO checks."""
from __future__ import annotations

import re
from typing import List

from ..models import Check
from . import C, home, html_pages, pct, share, short


def run(site, opts) -> List[Check]:
    h = home(site)
    pages = html_pages(site)
    checks: List[Check] = []
    if not h:
        return checks

    # ---------------------------------------------------------------- title
    title = h.title.strip()
    titles = [p.title.strip() for p in pages if p.title.strip()]
    dup_titles = len(titles) - len(set(titles))
    if not title:
        st, ev = "fail", "The homepage has no <title> element."
    elif not 15 <= len(title) <= 65:
        st, ev = "warn", f"Homepage title is {len(title)} characters: “{short(title, 110)}”."
    else:
        st, ev = "pass", f"Homepage title is {len(title)} characters: “{short(title, 110)}”."
    checks.append(C(
        "seo.title", "seo", "Title tags are present and well sized", st, 2.0,
        ev,
        "Titles are the strongest on-page relevance signal and the headline of every search result.",
        "Write a unique 30–60 character title that leads with the primary customer query, then the brand.",
        impact=4, effort=1,
        snippet="<title>Primary service + city | Brand name</title>",
    ))

    # ------------------------------------------------------ meta description
    md = h.meta_description.strip()
    descs = [p.meta_description.strip() for p in pages if p.meta_description.strip()]
    dup_desc = len(descs) - len(set(descs))
    if not md:
        st, ev = "fail", "No meta description on the homepage."
    elif not 60 <= len(md) <= 165:
        st, ev = "warn", f"Meta description is {len(md)} characters: “{short(md, 130)}”."
    else:
        st, ev = "pass", f"Meta description is {len(md)} characters and well sized."
    checks.append(C(
        "seo.meta_description", "seo", "Meta descriptions are written to earn clicks", st, 1.8,
        ev,
        "Descriptions do not change rankings directly, but they control click-through rate — and CTR compounds.",
        "Write a 120–155 character description with the outcome, a proof point and a call to action.",
        impact=3, effort=1,
        snippet='<meta name="description" content="Outcome + proof + call to action. 120–155 characters.">',
    ))

    # ------------------------------------------------------------------- H1
    h1s = h.h1
    if len(h1s) == 1 and h1s[0]:
        st, ev = "pass", f"Exactly one H1: “{short(h1s[0], 110)}”."
    elif len(h1s) == 0:
        st, ev = "fail", "The homepage has no H1 heading."
    else:
        st, ev = "warn", f"{len(h1s)} H1 headings found: " + "; ".join(short(x, 50) for x in h1s[:3]) + "."
    checks.append(C(
        "seo.h1", "seo", "One clear H1 per page", st, 1.8, ev,
        "The H1 tells search engines and AI models what the page is about in one sentence.",
        "Keep a single H1 that states the offer in the customer's language; demote the rest to H2.",
        impact=3, effort=1,
        snippet="<h1>Website design for dental clinics in Austin</h1>",
    ))

    # ------------------------------------------------------------- headings
    h2_count = len(h.h2)
    if h2_count >= 3:
        st, ev = "pass", f"{h2_count} H2 sections structure the homepage."
    elif h2_count >= 1:
        st, ev = "warn", f"Only {h2_count} H2 section(s) on the homepage."
    else:
        st, ev = "warn", "No H2 sections found; the page is one undifferentiated block."
    checks.append(C(
        "seo.headings", "seo", "Headings structure the content", st, 1.0, ev,
        "Structured headings create scannable answers and extractable snippets for search and AI engines.",
        "Break the page into H2 sections that answer one buyer question each.",
        impact=2, effort=2,
    ))

    # -------------------------------------------------------------- canonical
    can = (h.canonical or "").strip()
    if can:
        if can.rstrip("/") == (h.final_url or "").rstrip("/"):
            st, ev = "pass", "Self-referencing canonical tag is present."
        else:
            st, ev = "warn", f"Canonical points to a different URL: {short(can, 100)}."
    else:
        st, ev = "warn", "No canonical tag on the homepage."
    checks.append(C(
        "seo.canonical", "seo", "Canonical URLs prevent duplicate content", st, 1.0, ev,
        "Canonicals consolidate ranking signals when the same page is reachable through several URLs.",
        "Add a self-referencing canonical on every indexable page; point variants to the primary URL.",
        impact=2, effort=1,
        snippet=f'<link rel="canonical" href="{h.final_url}">',
    ))

    # ---------------------------------------------------------- indexability
    robots_meta = (h.robots_meta or "") + " " + (h.headers.get("x-robots-tag") or "").lower()
    if "noindex" in robots_meta or "none" in robots_meta:
        st, ev = "fail", f"The homepage is marked noindex: “{short(robots_meta, 90)}”."
    else:
        st, ev = "pass", "The homepage is indexable (no noindex directive)."
    checks.append(C(
        "seo.indexability", "seo", "The homepage is indexable", st, 2.0, ev,
        "A noindex tag removes the page from search results entirely — an easy, catastrophic mistake.",
        "Remove noindex from pages that should rank; keep it only on thank-you and admin pages.",
        impact=5, effort=1,
    ))

    # ---------------------------------------------------------------- sitemap
    n = len(site.sitemap_urls)
    if n >= 10:
        st, ev = "pass", f"XML sitemap found with {n} URLs."
    elif n > 0:
        st, ev = "warn", f"Sitemap found but only {n} URLs were listed."
    else:
        st, ev = "fail", "No usable XML sitemap found (checked robots.txt and /sitemap.xml)."
    checks.append(C(
        "seo.sitemap", "seo", "An XML sitemap lists the important pages", st, 1.4, ev,
        "Sitemaps speed up discovery of new pages by search engines and AI crawlers.",
        "Generate /sitemap.xml, list only canonical 200-status pages and reference it in robots.txt.",
        impact=4, effort=2,
        snippet="Sitemap: https://example.com/sitemap.xml",
    ))

    # ----------------------------------------------------------------- robots
    from ..net import star_blocks_all

    if not site.robots.strip():
        st, ev = "warn", "No robots.txt was returned."
    elif star_blocks_all(site.robots):
        st, ev = "fail", "The wildcard group in robots.txt disallows the entire site."
    else:
        st, ev = "pass", "robots.txt is present and does not block the whole site for regular crawlers."
    checks.append(C(
        "seo.robots", "seo", "robots.txt is present and sane", st, 1.0, ev,
        "robots.txt guides crawlers; an accidental global disallow can erase organic traffic overnight.",
        "Publish a minimal robots.txt that blocks admin paths and points to the sitemap.",
        impact=4, effort=1,
        snippet="User-agent: *\nDisallow: /admin/\nAllow: /\n\nSitemap: https://example.com/sitemap.xml",
    ))

    # ---------------------------------------------------------- internal links
    internal = h.internal_link_count
    if internal >= 15 and len(pages) >= 5:
        st, ev = "pass", f"{internal} internal links on the homepage; {len(pages)} pages crawled."
    elif internal >= 6:
        st, ev = "warn", f"{internal} internal links on the homepage; {len(pages)} pages crawled."
    else:
        st, ev = "fail", f"Only {internal} internal links on the homepage."
    checks.append(C(
        "seo.internal_links", "seo", "Internal links spread authority and discovery", st, 1.2, ev,
        "Internal links help crawlers find pages and help visitors (and AI) understand site structure.",
        "Link from the homepage to every money page and key service page with descriptive anchor text.",
        impact=3, effort=2,
    ))

    # ------------------------------------------------------------ URL quality
    bad = 0
    for p in pages:
        path = re.sub(r"^https?://[^/]+", "", p.url)
        if "?" in p.url or path.count("/") > 4 or re.search(r"[A-Z]|%[0-9a-f]{2}", path):
            bad += 1
    bad_share = pct(bad, len(pages))
    if bad_share <= 15:
        st, ev = "pass", f"{bad_share}% of crawled URLs are clean."
    elif bad_share <= 40:
        st, ev = "warn", f"{bad_share}% of crawled URLs contain parameters, deep nesting or uppercase characters."
    else:
        st, ev = "warn", f"{bad_share}% of crawled URLs are hard to read and share."
    checks.append(C(
        "seo.url_quality", "seo", "URLs are short, stable and readable", st, 0.8, ev,
        "Clean URLs are easier to cite, share and remember; query-string URLs often fragment rankings.",
        "Use lowercase, hyphenated paths; avoid session IDs and unnecessary parameters.",
        impact=2, effort=3,
    ))

    # -------------------------------------------------------------- Open Graph
    og = h.og
    if og.get("title") and og.get("description") and og.get("image"):
        st, ev = "pass", "Open Graph title, description and image are all present."
    elif og:
        st, ev = "warn", "Open Graph tags are incomplete: " + ", ".join(sorted(og.keys())[:6]) + "."
    else:
        st, ev = "fail", "No Open Graph tags found."
    checks.append(C(
        "seo.og", "seo", "Social sharing tags are complete", st, 0.9, ev,
        "Shared links are a free acquisition channel; missing previews reduce click-through.",
        "Add og:title, og:description, og:image (1200×630) and og:url to every page.",
        impact=2, effort=1,
        snippet='<meta property="og:title" content="…">\n<meta property="og:description" content="…">\n<meta property="og:image" content="https://example.com/og.png">',
    ))

    # ------------------------------------------------------------ Twitter card
    if h.twitter.get("card"):
        st, ev = "pass", f"Twitter card type: {h.twitter.get('card')}."
    else:
        st, ev = "warn", "No Twitter/X card metadata found."
    checks.append(C(
        "seo.twitter", "seo", "X/Twitter cards are configured", st, 0.4, ev,
        "Card metadata controls how links look when shared on X.",
        "Add twitter:card=summary_large_image plus title, description and image.",
        impact=1, effort=1,
    ))

    # ------------------------------------------------------- structured data
    types = h.jsonld_types
    if types and not h.schema_errors:
        st, ev = "pass", "JSON-LD found with types: " + ", ".join(types[:8]) + "."
    elif types:
        st, ev = "warn", f"JSON-LD found ({', '.join(types[:5])}) but {len(h.schema_errors)} block(s) failed to parse."
    else:
        st, ev = "fail", "No JSON-LD structured data on the homepage."
    checks.append(C(
        "seo.structured_data", "seo", "Structured data describes the business", st, 1.4, ev,
        "Schema.org markup is how search engines and AI agents read facts about the business without guessing.",
        "Add Organization/LocalBusiness schema with name, url, logo, address and sameAs profiles.",
        impact=4, effort=2,
    ))

    # --------------------------------------------------------------- alt text
    imgs = h.images
    if imgs:
        with_alt = sum(1 for i in imgs if i.alt is not None)
        coverage = pct(with_alt, len(imgs))
        if coverage >= 90:
            st, ev = "pass", f"{coverage}% of {len(imgs)} images have an alt attribute."
        elif coverage >= 60:
            st, ev = "warn", f"{coverage}% of {len(imgs)} images have an alt attribute."
        else:
            st, ev = "fail", f"Only {coverage}% of {len(imgs)} images have an alt attribute."
    else:
        coverage = 100.0
        st, ev = "pass", "No images in the initial HTML (or images load via CSS/JS)."
    checks.append(C(
        "seo.alt_text", "seo", "Images carry descriptive alt text", st, 1.2, ev,
        "Alt text feeds image search and accessibility; it is also read by AI agents that cannot see images.",
        "Describe what each meaningful image shows; use empty alt=\"\" for decorative images.",
        impact=3, effort=2,
    ))

    # ---------------------------------------------------------- thin content
    if pages:
        thin = sum(1 for p in pages if p.word_count < 300)
        thin_share = pct(thin, len(pages))
        if thin_share <= 20:
            st, ev = "pass", f"{thin_share}% of crawled pages have fewer than 300 words."
        elif thin_share <= 50:
            st, ev = "warn", f"{thin_share}% of crawled pages have fewer than 300 words."
        else:
            st, ev = "fail", f"{thin_share}% of crawled pages are thin (<300 words)."
    else:
        thin_share, st, ev = 0, "warn", "No pages could be analysed."
    checks.append(C(
        "seo.thin_content", "seo", "Pages have enough substance to rank", st, 1.0, ev,
        "Thin pages rarely satisfy search intent and dilute site quality signals.",
        "Merge or expand thin pages; aim for 600–1,200 words of specific, useful content on money pages.",
        impact=3, effort=4,
    ))

    # ------------------------------------------------------ duplicate titles
    if dup_titles == 0:
        st, ev = "pass", "All crawled titles are unique."
    elif dup_titles <= 2:
        st, ev = "warn", f"{dup_titles} duplicate title(s) across crawled pages."
    else:
        st, ev = "fail", f"{dup_titles} duplicate titles across crawled pages (out of {len(pages)})."
    checks.append(C(
        "seo.duplicate_titles", "seo", "Titles and descriptions are unique per page", st, 0.9, ev,
        "Duplicates force search engines to guess which page should rank and flatten CTR.",
        "Give every page a distinct title and description that reflects its specific intent.",
        impact=2, effort=2,
    ))

    # ----------------------------------------------------------- broken links
    broken = len(site.broken_links)
    if broken == 0:
        st, ev = "pass", "No broken links found in the checked sample."
    elif broken <= 2:
        st, ev = "warn", f"{broken} broken link(s): " + ", ".join(b["url"] for b in site.broken_links[:3])
    else:
        st, ev = "fail", f"{broken} broken links found: " + ", ".join(b["url"] for b in site.broken_links[:4])
    checks.append(C(
        "seo.broken_links", "seo", "No broken links", st, 1.4, ev,
        "Broken links waste crawl budget, frustrate visitors and signal neglect to both users and engines.",
        "Fix or redirect every 4xx/5xx link; re-check quarterly.",
        impact=3, effort=2,
    ))

    # ------------------------------------------------------------ HTTP status
    redirects = int(site.meta.get("home_redirects") or 0)
    if h.status == 200 and redirects <= 1:
        st, ev = "pass", f"Homepage returns HTTP 200 with {redirects} redirect(s)."
    elif h.status == 200:
        st, ev = "warn", f"Homepage returns 200 after {redirects} redirects."
    else:
        st, ev = "fail", f"Homepage returns HTTP {h.status}."
    checks.append(C(
        "seo.http_status", "seo", "Pages return clean 200 responses", st, 1.0, ev,
        "Redirect chains slow every visit and leak authority.",
        "Point the canonical host and protocol directly at the final URL; avoid chains.",
        impact=3, effort=2,
    ))

    # ------------------------------------------------------------------- lang
    if h.lang and re.match(r"^[a-zA-Z]{2,3}(-[a-zA-Z0-9]{2,8})*$", h.lang):
        st, ev = "pass", f"Page language declared as “{h.lang}”."
    else:
        st, ev = "warn", "The <html lang> attribute is missing or invalid."
    checks.append(C(
        "seo.lang", "seo", "Page language is declared", st, 0.5, ev,
        "Language declarations improve search targeting and are required for screen readers.",
        'Set <html lang="en"> (or the correct locale) on every page.',
        impact=2, effort=1,
    ))

    # ------------------------------------------------------ image dimensions
    if h.images:
        sized = sum(1 for i in h.images if i.width and i.height)
        p = pct(sized, len(h.images))
        st = "pass" if p >= 80 else ("warn" if p >= 40 else "fail")
        ev = f"{p}% of images declare width and height attributes."
    else:
        st, ev = "info", "No images in the initial HTML."
    checks.append(C(
        "seo.image_dimensions", "seo", "Images reserve space to prevent layout shift", st, 0.5, ev,
        "Missing dimensions cause cumulative layout shift (CLS), a ranking and UX problem.",
        "Always set width and height (or aspect-ratio) on images and embeds.",
        impact=2, effort=2,
    ))

    # ------------------------------------------------------------------- 404
    status404 = site.meta.get("soft404")
    if status404 == "ok":
        st, ev = "pass", "Unknown URLs return a proper 404 status."
    elif status404 == "soft":
        st, ev = "fail", "Unknown URLs return HTTP 200 — the site serves soft 404s."
    else:
        st, ev = "info", "404 behaviour could not be verified."
    checks.append(C(
        "seo.404", "seo", "Unknown URLs return a real 404", st, 0.6, ev,
        "Soft 404s create infinite crawlable duplicate pages and waste crawl budget.",
        "Return HTTP 404 for missing content and show a helpful page with links to key sections.",
        impact=2, effort=2,
    ))

    # ------------------------------------------------------------ viewport
    vp = (h.viewport or "").lower()
    if "width=device-width" in vp:
        st, ev = "pass", "Mobile viewport is configured."
    elif vp:
        st, ev = "warn", f"Viewport does not use width=device-width: “{short(vp, 60)}”."
    else:
        st, ev = "fail", "No viewport meta tag; mobile rendering is broken or zoomed out."
    checks.append(C(
        "seo.mobile_viewport", "seo", "The site is configured for mobile", st, 1.0, ev,
        "Most traffic is mobile; a missing viewport leads to unreadable pages and poor Core Web Vitals.",
        'Add <meta name="viewport" content="width=device-width, initial-scale=1">.',
        impact=4, effort=1,
    ))

    # -------------------------------------------------------------- favicon
    if re.search(r'rel=["\'][^"\']*icon', h.html, re.I):
        st, ev = "pass", "Favicon declared."
    else:
        st, ev = "warn", "No favicon link found."
    checks.append(C(
        "seo.favicon", "seo", "Favicon and touch icon are present", st, 0.3, ev,
        "A favicon improves recognisability in tabs, bookmarks and search results.",
        "Add /favicon.ico plus a 180×180 apple-touch-icon.",
        impact=1, effort=1,
    ))

    # --------------------------------------------------- www / host consistency
    www = site.meta.get("www_status")
    if www == "consistent":
        st, ev = "pass", "www and non-www hosts resolve consistently."
    elif www == "inconsistent":
        st, ev = "warn", "Both www and non-www hosts answer without redirecting to one canonical host."
    else:
        st, ev = "info", "Host consistency could not be verified."
    checks.append(C(
        "seo.host_consistency", "seo", "One canonical hostname", st, 0.5, ev,
        "Serving the same content on www and non-www splits links and rankings.",
        "301-redirect one host variant to the other and use it everywhere.",
        impact=2, effort=1,
    ))

    return checks
