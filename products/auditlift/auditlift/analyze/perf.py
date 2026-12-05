"""Performance and delivery checks (measured, not guessed)."""
from __future__ import annotations

import re
from typing import List

from ..models import Check
from . import C, home, pct, short


def kb(n: int | float) -> str:
    return f"{n/1024:.0f} KB" if n < 1024 * 1024 else f"{n/1048576:.1f} MB"


def run(site, opts) -> List[Check]:
    h = home(site)
    checks: List[Check] = []
    if not h:
        return checks
    r = site.resources or {}

    # ------------------------------------------------------------------ TTFB
    ttfb = int(r.get("warm_ttfb_ms") or h.time_to_first_byte_ms or 0)
    if ttfb == 0:
        st, ev = "info", "Time to first byte could not be measured."
    elif ttfb <= 400:
        st, ev = "pass", f"Warm server response: {ttfb} ms."
    elif ttfb <= 900:
        st, ev = "warn", f"Warm server response: {ttfb} ms (target < 400 ms)."
    else:
        st, ev = "fail", f"Warm server response: {ttfb} ms — the server is the bottleneck."
    checks.append(C(
        "perf.ttfb", "perf", "The server responds quickly", st, 2.2, ev,
        "TTFB is the floor for every other metric: no pixel can render before the first byte arrives.",
        "Enable page caching/CDN, upgrade hosting or remove slow plugins and database queries.",
        impact=4, effort=3,
    ))

    # ------------------------------------------------------------- HTML weight
    html_kb = (h.html_bytes or 0) / 1024
    if html_kb == 0:
        st, ev = "info", "HTML size not measured."
    elif html_kb <= 120:
        st, ev = "pass", f"HTML document: {html_kb:.0f} KB."
    elif html_kb <= 300:
        st, ev = "warn", f"HTML document: {html_kb:.0f} KB (target < 120 KB)."
    else:
        st, ev = "fail", f"HTML document: {html_kb:.0f} KB — bloated markup slows first paint."
    checks.append(C(
        "perf.html_size", "perf", "The HTML document is lean", st, 1.4, ev,
        "Large HTML delays parsing and often signals page-builder bloat.",
        "Remove unused page-builder sections, inline data blobs and excessive nested markup.",
        impact=3, effort=3,
    ))

    # ------------------------------------------------------------- compression
    if r.get("compressed"):
        st, ev = "pass", f"Response is compressed ({r.get('compress_type')})."
    else:
        st, ev = "fail", "No gzip/brotli compression on the HTML response."
    checks.append(C(
        "perf.compression", "perf", "Text responses are compressed", st, 1.6, ev,
        "Compression typically cuts HTML, CSS and JS transfer size by 60–80%.",
        "Enable Brotli (preferred) or gzip for text/html, CSS, JS, JSON and SVG.",
        impact=4, effort=1,
        snippet="# nginx\ngzip on;\ngzip_types text/html text/css application/javascript application/json image/svg+xml;\n# better: enable ngx_brotli",
    ))

    # ------------------------------------------------------------------ cache
    assets = int(r.get("assets_checked") or 0)
    cached = int(r.get("assets_cacheable") or 0)
    cc = str(r.get("cache_control") or "")
    if assets:
        p = pct(cached, assets)
        if p >= 70:
            st, ev = "pass", f"{p}% of checked CSS/JS assets have a cache lifetime ≥ 1 day."
        elif p >= 30:
            st, ev = "warn", f"Only {p}% of checked CSS/JS assets are cacheable for ≥ 1 day."
        else:
            st, ev = "fail", f"Only {p}% of checked assets are cacheable; repeat visits re-download everything."
    else:
        st, ev = "info", "No external CSS/JS assets were measured."
    checks.append(C(
        "perf.cache", "perf", "Static assets are cached aggressively", st, 1.4, ev,
        "Cache headers turn repeat visits into near-instant loads and reduce hosting cost.",
        "Serve hashed static assets with Cache-Control: public, max-age=31536000, immutable.",
        impact=3, effort=2,
        snippet="Cache-Control: public, max-age=31536000, immutable",
    ))

    # ------------------------------------------------------------- CSS/JS weight
    css = int(r.get("css_bytes") or 0)
    js = int(r.get("js_bytes") or 0)
    total = css + js
    if total == 0:
        st, ev = "info", "CSS/JS weight could not be measured."
    elif total <= 500 * 1024:
        st, ev = "pass", f"Measured CSS + JS: {kb(total)} ({kb(css)} CSS, {kb(js)} JS)."
    elif total <= 1_200 * 1024:
        st, ev = "warn", f"Measured CSS + JS: {kb(total)} ({kb(css)} CSS, {kb(js)} JS)."
    else:
        st, ev = "fail", f"Measured CSS + JS: {kb(total)} — heavy code delays interactivity."
    checks.append(C(
        "perf.css_js_weight", "perf", "CSS and JavaScript stay within budget", st, 2.0, ev,
        "Every kilobyte of code must be downloaded, parsed and executed on mid-range phones.",
        "Remove unused CSS/JS, drop duplicate libraries and split code per page.",
        impact=4, effort=4,
    ))

    # --------------------------------------------------------------- blocking
    bjs = int(r.get("blocking_js") or 0)
    bcss = int(r.get("blocking_css") or 0)
    blocking = bjs + (1 if bcss > 3 else 0)
    if blocking == 0:
        st, ev = "pass", f"{bcss} stylesheet(s), no render-blocking scripts in <head>."
    elif blocking <= 2:
        st, ev = "warn", f"{bcss} stylesheet(s) and {bjs} blocking script(s) in <head>."
    else:
        st, ev = "fail", f"{bcss} stylesheet(s) and {bjs} blocking script(s) delay first paint."
    checks.append(C(
        "perf.blocking", "perf", "No render-blocking resources in the head", st, 2.0, ev,
        "Blocking resources stop the browser from painting until they are downloaded and parsed.",
        "Add defer/async to non-critical scripts; inline critical CSS and load the rest asynchronously.",
        impact=4, effort=3,
        snippet='<script src="/app.js" defer></script>\n<link rel="preload" href="/style.css" as="style" onload="this.rel=\'stylesheet\'">',
    ))

    # ---------------------------------------------------------- third parties
    tp = int(r.get("third_party_count") or 0)
    hosts = r.get("third_party_hosts") or []
    if tp <= 4:
        st, ev = "pass", f"{tp} third-party host(s) detected."
    elif tp <= 9:
        st, ev = "warn", f"{tp} third-party hosts: " + ", ".join(hosts[:6]) + "."
    else:
        st, ev = "fail", f"{tp} third-party hosts — each one adds latency and privacy risk."
    checks.append(C(
        "perf.third_party", "perf", "Third-party scripts are under control", st, 1.5, ev,
        "Third-party tags are the most common cause of unpredictable slowdowns and consent violations.",
        "Inventory every tag, remove what is not measured, and load the rest after consent.",
        impact=3, effort=3,
    ))

    # ---------------------------------------------------------------- images
    formats = r.get("image_formats") or {}
    total_imgs = sum(int(v) for v in formats.values()) or 0
    modern = int(formats.get("webp", 0)) + int(formats.get("avif", 0)) + int(formats.get("svg", 0))
    lazy = sum(1 for i in h.images if (i.loading or "").lower() == "lazy")
    if total_imgs == 0:
        st, ev = "info", "No raster images in the initial HTML."
    else:
        mp = pct(modern, total_imgs)
        lp = pct(lazy, total_imgs)
        if mp >= 60 or (mp >= 40 and lp >= 40):
            st, ev = "pass", f"{mp}% modern formats, {lp}% lazy-loaded ({total_imgs} images)."
        elif mp >= 30 or lp >= 30:
            st, ev = "warn", f"{mp}% modern formats, {lp}% lazy-loaded ({total_imgs} images)."
        else:
            st, ev = "fail", f"{mp}% modern formats and {lp}% lazy loading across {total_imgs} images."
    checks.append(C(
        "perf.images", "perf", "Images are modern and lazy-loaded", st, 1.6, ev,
        "Images are usually the heaviest asset; WebP/AVIF plus lazy loading can halve page weight.",
        "Convert to WebP/AVIF, add srcset for responsive sizes, and lazy-load below-the-fold images.",
        impact=3, effort=3,
    ))

    # ------------------------------------------------------------------- DOM
    dom = int(r.get("dom_elements") or 0)
    if dom == 0:
        st, ev = "info", "DOM size not measured."
    elif dom <= 1500:
        st, ev = "pass", f"~{dom} DOM elements."
    elif dom <= 3000:
        st, ev = "warn", f"~{dom} DOM elements (target < 1,500)."
    else:
        st, ev = "fail", f"~{dom} DOM elements — layout and memory costs grow with every node."
    checks.append(C(
        "perf.dom", "perf", "The DOM is not oversized", st, 0.6, ev,
        "Large DOMs increase style recalculation, memory use and INP on low-end devices.",
        "Simplify page-builder markup and render long lists only when needed.",
        impact=2, effort=3,
    ))

    # ------------------------------------------------------------------ HTTP/2
    alpn = str((site.tls or {}).get("alpn") or "")
    h3 = any("HTTP/3" in t or "h3" in t for t in (site.tech or []))
    if alpn == "h2" or h3:
        st, ev = "pass", f"Modern transport available ({'HTTP/3' if h3 else alpn.upper()})."
    elif alpn:
        st, ev = "warn", f"Server negotiated {alpn}; HTTP/2 is not enabled."
    else:
        st, ev = "info", "HTTP protocol version could not be verified."
    checks.append(C(
        "perf.http2", "perf", "HTTP/2 or HTTP/3 is enabled", st, 0.6, ev,
        "Multiplexing removes head-of-line blocking and reduces connection overhead.",
        "Enable HTTP/2 at the CDN or origin; enable HTTP/3 where supported.",
        impact=2, effort=2,
    ))

    # ----------------------------------------------------------------- fonts
    fonts = int(r.get("font_files") or 0)
    if fonts == 0:
        st, ev = "info", "No web fonts referenced in the HTML."
    elif fonts <= 4:
        st, ev = "pass", f"{fonts} font file reference(s)."
    else:
        st, ev = "warn", f"{fonts} font file references — each variant is a separate download."
    checks.append(C(
        "perf.fonts", "perf", "Web fonts are limited and preloaded", st, 0.5, ev,
        "Every font weight and style is another blocking request; variable fonts solve most cases.",
        "Use one variable font, self-host it, preload the main file and add font-display: swap.",
        impact=2, effort=2,
        snippet='<link rel="preload" href="/fonts/brand.woff2" as="font" type="font/woff2" crossorigin>',
    ))

    # ------------------------------------------------------------- redirects
    red = int(site.meta.get("home_redirects") or 0)
    if red == 0:
        st, ev = "pass", "The homepage loads with no redirects."
    elif red == 1:
        st, ev = "warn", "The homepage goes through one redirect."
    else:
        st, ev = "fail", f"The homepage goes through {red} redirects."
    checks.append(C(
        "perf.redirects", "perf", "No redirect chains", st, 0.8, ev,
        "Each redirect adds a full round trip before the first byte of the real page.",
        "Link directly to the final URL and collapse multi-hop redirects into one 301.",
        impact=2, effort=2,
    ))

    # ------------------------------------------------------------------- CDN
    cdn = [t for t in (site.tech or []) if any(x in t for x in ("Cloudflare", "Vercel", "Netlify", "CDN"))]
    if cdn:
        st, ev = "pass", "CDN/edge delivery detected: " + ", ".join(cdn) + "."
    else:
        st, ev = "warn", "No CDN detected in headers."
    checks.append(C(
        "perf.cdn", "perf", "Assets are delivered from an edge network", st, 0.5, ev,
        "A CDN cuts latency for visitors far from the origin and absorbs traffic spikes.",
        "Put the site behind Cloudflare (free tier) or the host's built-in CDN.",
        impact=2, effort=2,
    ))

    # ------------------------------------------------------------- inline JS
    inline = int(r.get("inline_script_bytes") or 0)
    if inline <= 100 * 1024:
        st, ev = "pass", f"{kb(inline)} of inline script."
    elif inline <= 300 * 1024:
        st, ev = "warn", f"{kb(inline)} of inline script."
    else:
        st, ev = "fail", f"{kb(inline)} of inline script — cannot be cached and blocks parsing."
    checks.append(C(
        "perf.inline_js", "perf", "Inline JavaScript is minimal", st, 0.5, ev,
        "Inline scripts are re-downloaded on every page and delay HTML parsing.",
        "Move inline code to cached external files; keep only tiny bootstrapping snippets inline.",
        impact=2, effort=3,
    ))

    # ------------------------------------------------------------- resources
    worst = sorted(
        [x for x in (r.get("css") or []) + (r.get("js") or []) if int(x.get("bytes") or 0) > 0],
        key=lambda x: -int(x.get("bytes") or 0),
    )[:5]
    if worst:
        checks.append(C(
            "perf.heavy_assets", "perf", "Largest code assets are identified", "info", 0.1,
            "; ".join(f"{short(x['url'], 55)} ({kb(int(x['bytes']))})" for x in worst),
            "Knowing the heaviest files is the fastest route to a smaller page.",
            "Compress, split or defer the assets listed above.",
            impact=1, effort=1,
            details=[f"{x['url']} — {kb(int(x['bytes'] or 0))}" for x in worst],
        ))

    return checks
