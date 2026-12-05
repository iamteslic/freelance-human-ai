"""Site crawler: polite, bounded, and evidence-rich."""
from __future__ import annotations

import re
import time
import urllib.parse
from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set

from .config import AuditOptions
from .extract import detect_tech, extract_page, is_placeholder
from .models import Page
from .net import (
    Fetcher,
    email_auth,
    ensure_scheme,
    is_asset,
    normalize_url,
    registrable_domain,
    resolve_dns,
    tls_info,
)

PRIORITY_PATHS = (
    "about", "services", "service", "pricing", "price", "plans", "contact", "faq",
    "products", "solutions", "company", "team", "case", "portfolio", "work",
    "blog", "resources", "features", "how-it-works", "why-us", "reviews",
)
SKIP_PATHS = (
    "login", "signin", "sign-in", "register", "cart", "checkout", "account", "admin",
    "wp-admin", "wp-login", "search", "tag/", "author/", "page/", "feed", "print",
    "calendar", "events?", "webinar", "unsubscribe", "preferences",
)


@dataclass
class SiteData:
    target: str = ""
    final_url: str = ""
    pages: List[Page] = field(default_factory=list)
    robots: str = ""
    robots_ai: Dict[str, str] = field(default_factory=dict)
    sitemap_urls: List[str] = field(default_factory=list)
    llms_txt: str = ""
    llms_full: bool = False
    security_txt: bool = False
    ads_txt: bool = False
    humans_txt: bool = False
    broken_links: List[Dict[str, str]] = field(default_factory=list)
    resources: Dict[str, object] = field(default_factory=dict)
    tech: List[str] = field(default_factory=list)
    dns: Dict[str, object] = field(default_factory=dict)
    tls: Dict[str, object] = field(default_factory=dict)
    email_auth: Dict[str, object] = field(default_factory=dict)
    request_count: int = 0
    warnings: List[str] = field(default_factory=list)
    placeholder: bool = False
    blocked: bool = False
    http_fallback: bool = False
    started_at: str = ""
    duration_s: float = 0.0
    meta: Dict[str, object] = field(default_factory=dict)


class Crawler:
    def __init__(self, target: str, opts: AuditOptions) -> None:
        self.target = ensure_scheme(target)
        self.opts = opts
        self.fetcher = Fetcher(
            ua=opts.user_agent,
            timeout=opts.timeout,
            connect_timeout=opts.connect_timeout,
            delay=opts.delay,
            respect_robots=opts.respect_robots,
            verify=opts.verify_tls,
            deny_private=getattr(opts, "deny_private", False),
        )
        self.site = SiteData(target=self.target)
        self.seen: Set[str] = set()
        self.host = ""
        self.origin = ""
        self.domain = ""

    # ------------------------------------------------------------------ public
    def run(self) -> SiteData:
        t0 = time.monotonic()
        self.site.started_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        home = self._fetch_home()
        if home is None:
            self.site.duration_s = round(time.monotonic() - t0, 1)
            return self.site

        assert home is not None
        self.site.final_url = home.final_url or home.url
        split = urllib.parse.urlsplit(self.site.final_url)
        self.host = split.netloc
        self.origin = f"{split.scheme}://{split.netloc}"
        self.domain = registrable_domain(self.host)

        self.site.tls = tls_info(split.hostname or self.host)
        self.site.dns = resolve_dns(split.hostname or self.host)
        self.site.email_auth = email_auth(self.domain)
        self.site.tech = detect_tech(home.headers, home.text, home.final_url)
        self.site.placeholder = is_placeholder(home.text)

        if self.opts.respect_robots:
            self.fetcher.robots.load(self.origin, self.fetcher)
        self.site.robots = self.fetcher.robots.raw.get(self.origin, "")
        from .net import parse_ai_rules

        self.site.robots_ai = parse_ai_rules(self.site.robots)

        self._discover_sitemaps()
        self._probe_well_known()
        self._crawl(home)
        if self.opts.check_external_links:
            self._check_broken_links()
        else:
            self._check_broken_links(limit=min(12, self.opts.max_links_to_check))
        self._measure_resources()
        self.site.request_count = self.fetcher.request_count
        self.site.duration_s = round(time.monotonic() - t0, 1)
        return self.site

    # ------------------------------------------------------------------ steps
    def _fetch_home(self) -> Optional[Page]:
        url = self.target
        res = self.fetcher.get(url, max_bytes=3_000_000, allow_robots=True)
        if not res.ok and res.error.startswith("ssl-error") and url.startswith("https://"):
            alt = "http://" + url[len("https://"):]
            res2 = self.fetcher.get(alt, max_bytes=3_000_000, allow_robots=True)
            if res2.ok:
                self.site.http_fallback = True
                self.site.warnings.append(
                    "HTTPS failed, the site only answered over plain HTTP. This is a critical trust issue."
                )
                url, res = alt, res2
        if not res.ok:
            if res.status in (401, 403, 429):
                self.site.blocked = True
                self.site.warnings.append(
                    f"Homepage returned HTTP {res.status}. The site blocks automated access "
                    "(bot protection or IP filtering); some checks are limited."
                )
            else:
                self.site.warnings.append(
                    f"Homepage could not be fetched: {res.error or 'HTTP ' + str(res.status)}."
                )
        if res.status >= 400 or (res.error and not res.text):
            self.site.pages.append(
                Page(
                    url=url,
                    final_url=res.final_url or url,
                    status=res.status,
                    headers=res.headers,
                    error=res.error or f"HTTP {res.status}",
                )
            )
            return None
        if "html" not in res.content_type and res.content_type:
            self.site.warnings.append(f"Homepage content-type is {res.content_type}, not HTML.")
        page = extract_page(res, depth=0)
        self.seen.add(self._key(res.final_url or url))
        self.site.pages.append(page)
        self.meta_head = res
        self.site.meta["home_redirects"] = len(res.redirects)
        self.site.meta["home_status"] = res.status
        self.site.meta["home_headers"] = res.headers
        self.site.meta["set_cookie"] = res.headers.get("set-cookie", "")
        return page

    def _key(self, url: str) -> str:
        p = urllib.parse.urlsplit(url)
        path = p.path.rstrip("/") or "/"
        return f"{p.netloc.lower()}{path}?{p.query}" if p.query else f"{p.netloc.lower()}{path}"

    def _same_site(self, url: str) -> bool:
        host = urllib.parse.urlsplit(url).netloc.lower()
        if self.opts.include_subdomains:
            return registrable_domain(host) == self.domain
        return host == self.host.lower()

    def _discover_sitemaps(self) -> None:
        urls: List[str] = []
        for line in self.site.robots.splitlines():
            m = re.match(r"(?i)^sitemap:\s*(\S+)", line.strip())
            if m:
                urls.append(m.group(1))
        if not urls:
            urls = [self.origin + "/sitemap.xml"]
        found: List[str] = []
        for sm in urls[:2]:
            res = self.fetcher.get(sm, max_bytes=2_500_000, allow_robots=True)
            if res.status == 200 and res.text:
                found.extend(re.findall(r"<loc>\s*(.*?)\s*</loc>", res.text, re.I | re.S)[:2000])
                for sub in re.findall(r"<sitemap>\s*<loc>\s*(.*?)\s*</loc>", res.text, re.I | re.S)[:3]:
                    subres = self.fetcher.get(sub, max_bytes=1_500_000, allow_robots=True)
                    if subres.status == 200:
                        found.extend(
                            re.findall(r"<loc>\s*(.*?)\s*</loc>", subres.text, re.I | re.S)[:2000]
                        )
        clean: List[str] = []
        for u in found:
            u = normalize_url(u.strip())
            if u and self._same_site(u) and not is_asset(u) and u not in clean:
                clean.append(u)
        self.site.sitemap_urls = clean

    def _probe_well_known(self) -> None:
        for path, attr in (
            ("/llms.txt", "llms_txt"),
            ("/.well-known/security.txt", "security_txt"),
            ("/security.txt", "security_txt"),
            ("/ads.txt", "ads_txt"),
            ("/humans.txt", "humans_txt"),
        ):
            res = self.fetcher.get(self.origin + path, max_bytes=300_000, allow_robots=True)
            body = (res.text or "").strip()
            ctype = (res.headers.get("content-type") or "").lower()
            is_html = "html" in ctype or body[:15].lower().startswith(("<!doctype", "<html"))
            if res.status == 200 and body and not is_html:
                if attr == "llms_txt":
                    if body.startswith("#") or "## " in body[:2000]:
                        self.site.llms_txt = body[:100_000]
                elif attr == "security_txt":
                    if path == "/security.txt" and self.site.security_txt:
                        continue
                    if "contact:" in body.lower():
                        self.site.security_txt = True
                elif attr == "ads_txt":
                    if not body.lower().startswith("<") and "," in body:
                        self.site.ads_txt = True
                elif attr == "humans_txt":
                    if not body.lower().startswith("<"):
                        self.site.humans_txt = True
        full = self.fetcher.get(self.origin + "/llms-full.txt", max_bytes=80_000, allow_robots=True)
        fbody = (full.text or "").strip()
        fctype = (full.headers.get("content-type") or "").lower()
        self.site.llms_full = bool(
            full.status == 200 and fbody and "html" not in fctype
            and not fbody[:15].lower().startswith(("<!doctype", "<html"))
        )

        # Soft-404 probe: a random URL must not return 200.
        probe = self.fetcher.get(
            self.origin + "/auditlift-missing-page-9f3a2c", max_bytes=60_000, allow_robots=True
        )
        if probe.status in (404, 410):
            self.site.meta["soft404"] = "ok"
        elif probe.status == 200:
            self.site.meta["soft404"] = "soft"

        # Host consistency: the www/non-www twin should redirect to one canonical host.
        host = urllib.parse.urlsplit(self.origin).netloc
        twin = ("www." + host) if not host.startswith("www.") else host[4:]
        if self.domain and twin and twin != host:
            t = self.fetcher.head(f"{urllib.parse.urlsplit(self.origin).scheme}://{twin}/")
            if t.status in (301, 302, 307, 308) and t.final_url:
                self.site.meta["www_status"] = "consistent"
            elif t.status == 200:
                self.site.meta["www_status"] = "inconsistent"
            else:
                self.site.meta["www_status"] = "consistent"

        # Common accidental exposures (public URLs only; read-only probes).
        exposures: List[str] = []
        probes = {
            "/.git/config": ("[core]", "repositoryformatversion"),
            "/.env": ("APP_KEY", "DB_PASSWORD", "SECRET", "API_KEY"),
            "/wp-config.php.bak": ("DB_PASSWORD", "DB_NAME"),
            "/backup.zip": ("PK",),
            "/.DS_Store": ("Bud1",),
            "/phpinfo.php": ("phpinfo()", "PHP Version"),
            "/server-status": ("Apache Server Status",),
        }
        if self.opts.audit_security:
            for path, markers in probes.items():
                try:
                    p = self.fetcher.get(self.origin + path, max_bytes=4000, allow_robots=True)
                except Exception:
                    continue
                if p.status == 200 and p.body:
                    head = p.body[:3000].decode("utf-8", "ignore")
                    if any(m in head for m in markers) or (
                        path.endswith((".zip", ".DS_Store")) and p.body[:4] in (b"PK\x03\x04", b"\x00\x00\x00\x01Bud1")
                    ):
                        exposures.append(path)
        self.site.meta["exposures"] = exposures

    def _crawl(self, home: Page) -> None:
        queue: deque = deque()
        queued: Set[str] = {self._key(home.final_url or home.url)}

        def enqueue(url: str, depth: int, priority: bool = False) -> None:
            if len(queued) >= self.opts.max_pages * 4:
                return
            u = normalize_url(url)
            if not u or not self._same_site(u) or is_asset(u):
                return
            low = u.lower()
            if any(s in low for s in SKIP_PATHS):
                return
            k = self._key(u)
            if k in self.seen or k in queued:
                return
            queued.add(k)
            if priority:
                queue.appendleft((u, depth))
            else:
                queue.append((u, depth))

        for link in home.links:
            if link.internal and not link.is_asset:
                low = link.href.lower()
                pri = any(p in low for p in PRIORITY_PATHS)
                enqueue(link.href, 1, priority=pri)

        sitemap_priority = [u for u in self.site.sitemap_urls if any(p in u.lower() for p in PRIORITY_PATHS)]
        for u in sitemap_priority[: self.opts.max_pages]:
            enqueue(u, 1, priority=True)
        for u in self.site.sitemap_urls:
            enqueue(u, 1)

        while queue and len(self.site.pages) < self.opts.max_pages:
            url, depth = queue.popleft()
            if depth > 2:
                continue
            if self.opts.respect_robots and not self.fetcher.robots.allowed(url):
                continue
            res = self.fetcher.get(url, max_bytes=1_500_000, referer=self.site.final_url)
            if not res.ok:
                continue
            if "html" not in res.content_type and res.content_type:
                continue
            page = extract_page(res, depth=depth)
            if not page.text and not page.title:
                continue
            if page.canonical:
                can = normalize_url(page.canonical, page.final_url)
                if can and is_asset(can):
                    pass
            self.seen.add(self._key(page.final_url or url))
            self.site.pages.append(page)
            for link in page.links:
                if link.internal and not link.is_asset and depth < 2:
                    enqueue(link.href, depth + 1)

        if len(self.site.sitemap_urls) > 0 and len(self.site.pages) <= 1:
            self.site.warnings.append(
                "A sitemap exists but no internal pages could be crawled; content may be client-side rendered."
            )

    def _check_broken_links(self, limit: int = 30) -> None:
        candidates: List[str] = []
        internal: List[str] = []
        external: List[str] = []
        for page in self.site.pages:
            for link in page.links:
                if link.is_asset:
                    continue
                if link.internal:
                    internal.append(link.href)
                elif self.opts.check_external_links:
                    external.append(link.href)
        for group in (internal, external):
            for href in group:
                if href not in candidates:
                    candidates.append(href)
        candidates = candidates[: max(0, min(limit, self.opts.max_links_to_check))]
        for href in candidates:
            if self._key(href) in self.seen:
                continue
            res = self.fetcher.head(href)
            if res.status == 0 and res.error:
                continue
            if res.status >= 400 or (res.status == 0 and res.final_url == "" and res.error):
                self.site.broken_links.append(
                    {"url": href, "status": str(res.status or res.error), "source": self.site.final_url}
                )
            elif res.final_url and res.final_url.rstrip("/") != href.rstrip("/"):
                # Record redirect chains on internal links as informational breakage risk.
                pass

    def _measure_resources(self) -> None:
        home = self.site.pages[0] if self.site.pages else None
        if not home:
            return
        css: List[Dict[str, object]] = []
        js: List[Dict[str, object]] = []
        img: List[Dict[str, object]] = []
        blocking_js = 0
        third_party: Set[str] = set()

        for src in home.stylesheets[:8]:
            u = normalize_url(src, home.final_url)
            if not u:
                continue
            res = self.fetcher.get(u, max_bytes=600_000, allow_robots=True)
            css.append({
                "url": u, "bytes": res.size, "status": res.status,
                "cache": res.headers.get("cache-control", ""),
                "encoding": res.headers.get("content-encoding", ""),
            })
            if registrable_domain(urllib.parse.urlsplit(u).netloc) != self.domain:
                third_party.add(urllib.parse.urlsplit(u).netloc)

        for s in home.scripts:
            src = s.get("src") or ""
            if src:
                u = normalize_url(src, home.final_url)
                if not u:
                    continue
                res = self.fetcher.get(u, max_bytes=600_000, allow_robots=True)
                js.append({
                    "url": u, "bytes": res.size, "status": res.status,
                    "async": s.get("async"), "defer": s.get("defer"),
                    "cache": res.headers.get("cache-control", ""),
                })
                if s.get("in_head") and not s.get("async") and not s.get("defer"):
                    blocking_js += 1
                if registrable_domain(urllib.parse.urlsplit(u).netloc) != self.domain:
                    third_party.add(urllib.parse.urlsplit(u).netloc)
            if len(css) + len(js) >= self.opts.max_resource_checks:
                break

        # Warm TTFB: the cold request includes DNS + TLS, which is not what users feel on repeat visits.
        warm = self.fetcher.get(home.final_url or home.url, max_bytes=250_000, allow_robots=True)
        warm_ttfb = warm.ttfb_ms

        for im in home.images[:8]:
            u = normalize_url(im.src, home.final_url)
            if not u:
                continue
            res = self.fetcher.head(u)
            size = 0
            try:
                size = int(res.headers.get("content-length") or 0)
            except Exception:
                size = 0
            img.append({"url": u, "bytes": size, "status": res.status})

        formats: Dict[str, int] = {}
        for im in home.images:
            ext = (urllib.parse.urlsplit(im.src).path.rsplit(".", 1)[-1] or "").lower()
            if ext in ("jpg", "jpeg", "png", "gif", "webp", "avif", "svg", "bmp", "tiff"):
                formats[ext] = formats.get(ext, 0) + 1

        total_css = sum(int(x["bytes"] or 0) for x in css)
        total_js = sum(int(x["bytes"] or 0) for x in js)
        cached = sum(
            1 for x in css + js if re.search(r"max-age=(\d+)", str(x.get("cache") or "")) and
            int(re.search(r"max-age=(\d+)", str(x.get("cache"))).group(1)) >= 86400
        )
        self.site.resources = {
            "css": css,
            "js": js,
            "images": img,
            "css_bytes": total_css,
            "js_bytes": total_js,
            "image_bytes": sum(int(x["bytes"] or 0) for x in img),
            "blocking_css": len(home.stylesheets),
            "blocking_js": blocking_js,
            "script_count": len(home.scripts),
            "stylesheet_count": len(home.stylesheets),
            "third_party_hosts": sorted(third_party)[:20],
            "third_party_count": len(third_party),
            "image_formats": formats,
            "html_bytes": home.html_bytes,
            "inline_script_bytes": sum(int(s.get("inline_len") or 0) for s in home.scripts),
            "dom_elements": len(re.findall(r"<([a-zA-Z][\w-]*)", home.html)),
            "warm_ttfb_ms": warm_ttfb,
            "assets_cacheable": cached,
            "assets_checked": len(css) + len(js),
            "font_files": len(re.findall(r"\.(?:woff2?|ttf|otf|eot)\b", home.html, re.I)),
            "compressed": bool(home.headers.get("content-encoding")),
            "compress_type": home.headers.get("content-encoding", ""),
            "cache_control": home.headers.get("cache-control", ""),
        }
