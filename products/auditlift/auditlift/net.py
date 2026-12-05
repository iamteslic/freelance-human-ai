"""Network layer: polite fetching, DNS and TLS inspection."""
from __future__ import annotations

import ipaddress
import re
import socket
import ssl
import subprocess
import time
import urllib.parse
import urllib.robotparser
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

import requests
from requests.adapters import HTTPAdapter

from .models import Fetched

try:  # urllib3 v1/v2 compatibility
    from urllib3.util.retry import Retry
except Exception:  # pragma: no cover
    Retry = None  # type: ignore

MAX_HTML_BYTES = 4_000_000

MULTI_SUFFIXES = {
    "co.uk", "org.uk", "ac.uk", "gov.uk", "me.uk", "ltd.uk", "plc.uk",
    "com.au", "net.au", "org.au", "edu.au", "gov.au", "id.au",
    "co.nz", "net.nz", "org.nz", "govt.nz", "ac.nz",
    "co.za", "org.za", "net.za", "gov.za", "ac.za",
    "com.br", "net.br", "org.br", "gov.br", "edu.br",
    "com.mx", "org.mx", "gob.mx", "edu.mx",
    "com.ar", "org.ar", "gob.ar", "edu.ar",
    "com.co", "net.co", "org.co", "gov.co", "edu.co",
    "com.tr", "net.tr", "org.tr", "gov.tr", "edu.tr",
    "com.ua", "net.ua", "org.ua", "gov.ua", "edu.ua", "kiev.ua",
    "co.il", "org.il", "ac.il", "gov.il", "net.il",
    "com.sg", "edu.sg", "gov.sg", "org.sg", "net.sg",
    "com.hk", "org.hk", "edu.hk", "gov.hk", "net.hk",
    "com.tw", "org.tw", "edu.tw", "gov.tw", "net.tw",
    "co.jp", "or.jp", "ne.jp", "ac.jp", "go.jp",
    "co.kr", "or.kr", "ne.kr", "ac.kr", "go.kr",
    "com.cn", "net.cn", "org.cn", "gov.cn", "edu.cn",
    "com.my", "net.my", "org.my", "gov.my", "edu.my",
    "co.id", "or.id", "net.id", "go.id", "ac.id",
    "com.ph", "net.ph", "org.ph", "gov.ph", "edu.ph",
    "co.th", "or.th", "net.th", "go.th", "ac.th",
    "com.vn", "net.vn", "org.vn", "gov.vn", "edu.vn",
    "com.pk", "net.pk", "org.pk", "gov.pk", "edu.pk",
    "com.eg", "net.eg", "org.eg", "gov.eg", "edu.eg",
    "com.sa", "net.sa", "org.sa", "gov.sa", "edu.sa",
    "com.ae", "net.ae", "org.ae", "gov.ae", "ac.ae",
    "co.ke", "or.ke", "ne.ke", "go.ke", "ac.ke",
    "com.ng", "net.ng", "org.ng", "gov.ng", "edu.ng",
    "com.gh", "org.gh", "gov.gh", "edu.gh",
    "co.zw", "org.zw", "gov.zw", "ac.zw",
    "com.bd", "net.bd", "org.bd", "gov.bd", "edu.bd",
    "com.np", "org.np", "gov.np", "edu.np",
    "com.lk", "org.lk", "gov.lk", "edu.lk",
    "co.ma", "org.ma", "gov.ma", "ac.ma",
    "com.tn", "org.tn", "gov.tn", "edu.tn",
    "com.dz", "org.dz", "gov.dz", "edu.dz",
    "co.ao", "org.ao", "gov.ao", "edu.ao",
    "com.pl", "net.pl", "org.pl", "gov.pl", "edu.pl", "waw.pl",
    "com.ru", "net.ru", "org.ru", "msk.ru", "spb.ru",
    "co.at", "or.at", "ac.at", "gv.at",
    "com.de", "net.de", "org.de",
    "co.it", "org.it", "gov.it", "edu.it",
    "co.es", "org.es", "gob.es", "edu.es",
    "co.pt", "org.pt", "gov.pt", "edu.pt",
    "co.nl", "org.nl", "gov.nl", "edu.nl",
    "co.be", "org.be", "gov.be", "ac.be",
    "co.ch", "org.ch", "gov.ch", "edu.ch",
    "co.se", "org.se", "gov.se", "edu.se",
    "co.no", "org.no", "gov.no", "edu.no",
    "co.dk", "org.dk", "gov.dk", "edu.dk",
    "co.fi", "org.fi", "gov.fi", "edu.fi",
    "co.hu", "org.hu", "gov.hu", "edu.hu",
    "co.cz", "org.cz", "gov.cz", "edu.cz",
    "com.gr", "org.gr", "gov.gr", "edu.gr",
    "co.ro", "org.ro", "gov.ro", "edu.ro",
    "bg", "com.bg", "org.bg", "gov.bg",
    "co.rs", "org.rs", "gov.rs", "edu.rs",
    "co.hr", "org.hr", "gov.hr", "edu.hr",
    "co.ba", "org.ba", "gov.ba", "edu.ba",
    "com.mk", "org.mk", "gov.mk", "edu.mk",
    "com.al", "org.al", "gov.al", "edu.al",
    "com.ge", "org.ge", "gov.ge", "edu.ge",
    "com.am", "org.am", "gov.am", "edu.am",
    "com.az", "org.az", "gov.az", "edu.az",
    "com.kz", "org.kz", "gov.kz", "edu.kz",
    "com.uz", "org.uz", "gov.uz", "edu.uz",
    "com.kg", "org.kg", "gov.kg", "edu.kg",
    "com.tj", "org.tj", "gov.tj", "edu.tj",
    "com.tm", "org.tm", "gov.tm", "edu.tm",
    "co.uz", "uz",
    "com.by", "org.by", "gov.by", "edu.by",
    "com.md", "org.md", "gov.md", "edu.md",
    "com.lv", "org.lv", "gov.lv", "edu.lv",
    "com.lt", "org.lt", "gov.lt", "edu.lt",
    "com.ee", "org.ee", "gov.ee", "edu.ee",
    "com.si", "org.si", "gov.si", "edu.si",
    "com.sk", "org.sk", "gov.sk", "edu.sk",
    "co.ve", "org.ve", "gob.ve", "edu.ve",
    "com.pe", "org.pe", "gob.pe", "edu.pe",
    "com.ec", "org.ec", "gob.ec", "edu.ec",
    "com.uy", "org.uy", "gub.uy", "edu.uy",
    "com.py", "org.py", "gov.py", "edu.py",
    "com.bo", "org.bo", "gob.bo", "edu.bo",
    "com.cl", "org.cl", "gob.cl", "edu.cl",
    "com.do", "org.do", "gob.do", "edu.do",
    "com.gt", "org.gt", "gob.gt", "edu.gt",
    "com.sv", "org.sv", "gob.sv", "edu.sv",
    "com.hn", "org.hn", "gob.hn", "edu.hn",
    "com.ni", "org.ni", "gob.ni", "edu.ni",
    "com.pa", "org.pa", "gob.pa", "edu.pa",
    "com.cr", "org.cr", "gob.cr", "edu.cr",
    "com.cu", "org.cu", "gob.cu", "edu.cu",
    "com.jm", "org.jm", "gov.jm", "edu.jm",
    "com.tt", "org.tt", "gov.tt", "edu.tt",
}


def registrable_domain(host: str) -> str:
    host = (host or "").split(":")[0].strip(".").lower()
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass
    parts = host.split(".")
    if len(parts) <= 2:
        return host
    if ".".join(parts[-2:]) in MULTI_SUFFIXES:
        return ".".join(parts[-3:])
    if parts[-1] == "uk" and len(parts) >= 3:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def normalize_url(url: str, base: str | None = None) -> Optional[str]:
    url = (url or "").strip()
    if not url or url.startswith(("#", "mailto:", "tel:", "javascript:", "data:", "sms:", "whatsapp:")):
        return None
    try:
        absu = urllib.parse.urljoin(base or "", url)
        p = urllib.parse.urlsplit(absu)
    except Exception:
        return None
    if p.scheme not in ("http", "https"):
        return None
    netloc = p.netloc.lower()
    if netloc.endswith(":80") and p.scheme == "http":
        netloc = netloc[:-3]
    if netloc.endswith(":443") and p.scheme == "https":
        netloc = netloc[:-4]
    path = p.path or "/"
    return urllib.parse.urlunsplit((p.scheme, netloc, path, p.query, ""))


def host_is_public(url_or_host: str) -> bool:
    """True if every resolved address is public (SSRF guard)."""
    try:
        parsed = urllib.parse.urlsplit(url_or_host)
        host = parsed.hostname if parsed.scheme else url_or_host.split("/")[0].split(":")[0]
        if not host:
            return False
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
                    or ip.is_multicast or ip.is_unspecified):
                return False
        return True
    except Exception:
        return False


def ensure_scheme(target: str) -> str:
    target = target.strip()
    if not re.match(r"^https?://", target, re.I):
        target = "https://" + target.lstrip("/")
    return normalize_url(target) or target


def is_asset(url: str) -> bool:
    path = urllib.parse.urlsplit(url).path.lower()
    return bool(
        re.search(
            r"\.(?:css|js|mjs|png|jpe?g|gif|svg|webp|avif|ico|bmp|tiff?|woff2?|ttf|otf|eot|"
            r"mp4|webm|mp3|wav|ogg|pdf|zip|rar|gz|tar|docx?|xlsx?|pptx?|xml|txt|json|rss|atom)$",
            path,
        )
    )


class Robots:
    """robots.txt cache with AI-crawler rule extraction."""

    AI_AGENTS = {
        "GPTBot": "OpenAI training crawler",
        "OAI-SearchBot": "OpenAI search index",
        "ChatGPT-User": "ChatGPT live browsing",
        "ClaudeBot": "Anthropic crawler",
        "Claude-User": "Claude live browsing",
        "PerplexityBot": "Perplexity index",
        "Perplexity-User": "Perplexity live browsing",
        "Google-Extended": "Gemini / Vertex training",
        "Applebot-Extended": "Apple Intelligence",
        "Bytespider": "ByteDance / TikTok",
        "CCBot": "Common Crawl",
        "cohere-ai": "Cohere",
        "meta-externalagent": "Meta AI",
        "Amazonbot": "Amazon",
        "YouBot": "You.com",
    }

    def __init__(self, ua: str = "*") -> None:
        self.ua = ua
        self._cache: Dict[str, urllib.robotparser.RobotFileParser] = {}
        self.raw: Dict[str, str] = {}

    def load(self, base: str, fetcher: "Fetcher") -> None:
        p = urllib.parse.urlsplit(base)
        origin = f"{p.scheme}://{p.netloc}"
        if origin in self._cache:
            return
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url(origin + "/robots.txt")
        try:
            res = fetcher.get(origin + "/robots.txt", max_bytes=800_000, allow_robots=True)
            if res.status == 200 and res.text:
                self.raw[origin] = res.text
                rp.parse(res.text.splitlines())
            else:
                self.raw[origin] = ""
                rp.parse([])
        except Exception:
            self.raw[origin] = ""
            rp.parse([])
        self._cache[origin] = rp

    def allowed(self, url: str) -> bool:
        p = urllib.parse.urlsplit(url)
        origin = f"{p.scheme}://{p.netloc}"
        rp = self._cache.get(origin)
        if rp is None:
            return True
        try:
            return rp.can_fetch(self.ua, url)
        except Exception:
            return True

    def ai_rules(self, base: str) -> Dict[str, str]:
        p = urllib.parse.urlsplit(base)
        raw = self.raw.get(f"{p.scheme}://{p.netloc}", "")
        return parse_ai_rules(raw)


def _groups(raw: str):
    groups = []
    agents: List[str] = []
    rules: List[tuple] = []
    for line in (raw or "").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(v)
        elif k in ("allow", "disallow"):
            if not agents:
                agents = ["*"]
            rules.append((k, v))
    if agents:
        groups.append((agents, rules))
    return groups


def star_blocks_all(raw: str) -> bool:
    """True only when the wildcard group disallows the whole site."""
    blocked = False
    allowed_all = False
    for agents, rules in _groups(raw):
        if "*" not in agents:
            continue
        for k, v in rules:
            if v == "/" and k == "disallow":
                blocked = True
            if v == "/" and k == "allow":
                allowed_all = True
    return blocked and not allowed_all


def parse_ai_rules(raw: str) -> Dict[str, str]:
    """Return agent -> 'blocked' | 'allowed' | 'unspecified' for AI crawlers."""
    groups: List[Tuple[List[str], List[str]]] = []
    agents: List[str] = []
    rules: List[str] = []
    for line in (raw or "").splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = line.split(":", 1)
        k, v = k.strip().lower(), v.strip()
        if k == "user-agent":
            if rules or (agents and v.lower() != agents[-1].lower() and rules):
                pass
            if rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(v)
        elif k in ("allow", "disallow"):
            if not agents:
                agents = ["*"]
            rules.append(f"{k}:{v}")
    if agents:
        groups.append((agents, rules))

    def match(agent: str) -> str:
        found = None
        for ags, rs in groups:
            for a in ags:
                if a.lower() == agent.lower():
                    found = rs
        if found is None:
            for ags, rs in groups:
                if "*" in ags:
                    found = rs
        if not found:
            return "unspecified"
        for r in found:
            k, v = r.split(":", 1)
            if v.strip() == "/" and k == "disallow":
                return "blocked"
        return "allowed"

    aliases = {
        "GPTBot": ["GPTBot"],
        "OAI-SearchBot": ["OAI-SearchBot"],
        "ChatGPT-User": ["ChatGPT-User"],
        "ClaudeBot": ["ClaudeBot", "anthropic-ai", "Claude-Web"],
        "Claude-User": ["Claude-User"],
        "PerplexityBot": ["PerplexityBot"],
        "Perplexity-User": ["Perplexity-User"],
        "Google-Extended": ["Google-Extended"],
        "Applebot-Extended": ["Applebot-Extended"],
        "CCBot": ["CCBot"],
        "Bytespider": ["Bytespider"],
        "meta-externalagent": ["meta-externalagent", "FacebookBot"],
        "Amazonbot": ["Amazonbot"],
        "YouBot": ["YouBot"],
    }
    out: Dict[str, str] = {}
    for label, names in aliases.items():
        state = "unspecified"
        for n in names:
            s = match(n)
            if s != "unspecified":
                state = s
                break
        out[label] = state
    return out


class Fetcher:
    def __init__(
        self,
        ua: str,
        timeout: float = 15.0,
        connect_timeout: float = 8.0,
        delay: float = 0.35,
        respect_robots: bool = True,
        verify: bool = True,
        deny_private: bool = False,
    ) -> None:
        self.ua = ua
        self.timeout = (connect_timeout, timeout)
        self.delay = delay
        self.respect_robots = respect_robots
        self.verify = verify
        self.deny_private = deny_private
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": ua,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Accept-Encoding": "gzip, deflate, br",
                "Upgrade-Insecure-Requests": "1",
            }
        )
        if Retry is not None:
            retry = Retry(total=2, backoff_factor=0.4, status_forcelist=(429, 500, 502, 503, 504))
            adapter = HTTPAdapter(max_retries=retry, pool_connections=16, pool_maxsize=16)
            self.session.mount("http://", adapter)
            self.session.mount("https://", adapter)
        self.robots = Robots(ua)
        self._last_host_time: Dict[str, float] = {}
        self.request_count = 0
        self.bytes_total = 0

    def _wait(self, host: str) -> None:
        last = self._last_host_time.get(host)
        if last and self.delay > 0:
            wait = self.delay - (time.monotonic() - last)
            if wait > 0:
                time.sleep(wait)
        self._last_host_time[host] = time.monotonic()

    def get(
        self,
        url: str,
        max_bytes: int = 1_500_000,
        allow_robots: bool = False,
        stream_first_byte: bool = True,
        referer: str = "",
    ) -> Fetched:
        out = Fetched(url=url)
        if self.respect_robots and not allow_robots:
            base = f"{urllib.parse.urlsplit(url).scheme}://{urllib.parse.urlsplit(url).netloc}"
            self.robots.load(base, self)
            if not self.robots.allowed(url):
                out.error = "blocked-by-robots"
                return out
        host = urllib.parse.urlsplit(url).netloc
        if self.deny_private and not host_is_public(url):
            out.error = "blocked-private-host"
            return out
        self._wait(host)
        t0 = time.monotonic()
        try:
            headers = {"Referer": referer} if referer else {}
            resp = self.session.get(
                url,
                timeout=self.timeout,
                verify=self.verify,
                stream=True,
                headers=headers,
                allow_redirects=not self.deny_private,
            )
            if self.deny_private:
                hops = 0
                while resp.is_redirect and hops < 5:
                    loc = resp.headers.get("location", "")
                    nxt = urllib.parse.urljoin(resp.url, loc)
                    if not host_is_public(nxt):
                        resp.close()
                        out.error = "blocked-private-redirect"
                        return out
                    out.redirects.append(nxt)
                    resp.close()
                    self._wait(urllib.parse.urlsplit(nxt).netloc)
                    resp = self.session.get(
                        nxt, timeout=self.timeout, verify=self.verify, stream=True,
                        headers=headers, allow_redirects=False,
                    )
                    hops += 1
            out.status = resp.status_code
            out.final_url = resp.url
            out.headers = {k.lower(): v for k, v in resp.headers.items()}
            if not out.redirects:
                out.redirects = [h.headers.get("location", "") for h in resp.history]
            out.ttfb_ms = int(resp.elapsed.total_seconds() * 1000)
            self.request_count += 1
            chunks: List[bytes] = []
            total = 0
            for chunk in resp.iter_content(16384):
                if not chunk:
                    continue
                chunks.append(chunk)
                total += len(chunk)
                if total >= max_bytes:
                    break
            out.body = b"".join(chunks)[:max_bytes]
            out.size = total
            self.bytes_total += total
            out.elapsed_ms = int((time.monotonic() - t0) * 1000)
            out.text = decode_body(out.body, resp)
            resp.close()
        except requests.exceptions.SSLError as exc:
            out.error = f"ssl-error: {exc}"[:300]
            out.elapsed_ms = int((time.monotonic() - t0) * 1000)
        except requests.exceptions.Timeout:
            out.error = "timeout"
            out.elapsed_ms = int((time.monotonic() - t0) * 1000)
        except requests.exceptions.RequestException as exc:
            out.error = f"{type(exc).__name__}: {exc}"[:300]
            out.elapsed_ms = int((time.monotonic() - t0) * 1000)
        except Exception as exc:  # pragma: no cover
            out.error = f"{type(exc).__name__}: {exc}"[:300]
            out.elapsed_ms = int((time.monotonic() - t0) * 1000)
        return out

    def head(self, url: str) -> Fetched:
        out = Fetched(url=url)
        if self.deny_private and not host_is_public(url):
            out.error = "blocked-private-host"
            return out
        host = urllib.parse.urlsplit(url).netloc
        self._wait(host)
        try:
            resp = self.session.head(
                url, timeout=self.timeout, verify=self.verify,
                allow_redirects=not self.deny_private,
            )
            if resp.status_code in (403, 405, 501):
                return self.probe(url)
            out.status = resp.status_code
            out.final_url = resp.url
            out.headers = {k.lower(): v for k, v in resp.headers.items()}
            self.request_count += 1
        except Exception as exc:
            out.error = f"{type(exc).__name__}"[:120]
        return out

    def probe(self, url: str) -> Fetched:
        out = Fetched(url=url)
        if self.deny_private and not host_is_public(url):
            out.error = "blocked-private-host"
            return out
        try:
            resp = self.session.get(
                url, timeout=self.timeout, verify=self.verify, stream=True,
                allow_redirects=not self.deny_private,
            )
            out.status = resp.status_code
            out.final_url = resp.url
            out.headers = {k.lower(): v for k, v in resp.headers.items()}
            self.request_count += 1
            resp.close()
        except Exception as exc:
            out.error = f"{type(exc).__name__}"[:120]
        return out


def decode_body(body: bytes, resp: requests.Response | None = None) -> str:
    if not body:
        return ""
    enc = ""
    if resp is not None:
        enc = resp.encoding or ""
        if not enc or enc.lower() in ("iso-8859-1", "latin-1"):
            ctype = resp.headers.get("content-type", "")
            m = re.search(r"charset=([\w\-]+)", ctype, re.I)
            if m:
                enc = m.group(1)
    if not enc:
        head = body[:4096].decode("ascii", "ignore")
        m = re.search(r"charset=[\"']?([\w\-]+)", head, re.I)
        if m:
            enc = m.group(1)
    if not enc:
        enc = "utf-8"
    try:
        return body.decode(enc, errors="replace")
    except LookupError:
        return body.decode("utf-8", errors="replace")


def resolve_dns(host: str) -> Dict[str, object]:
    info: Dict[str, object] = {"host": host, "a": [], "aaaa": [], "cname": "", "mx": [], "ns": []}
    try:
        infos = socket.getaddrinfo(host, None)
        for fam, _, _, _, sockaddr in infos:
            ip = sockaddr[0]
            if ":" in ip:
                if ip not in info["aaaa"]:
                    info["aaaa"].append(ip)
            elif ip not in info["a"]:
                info["a"].append(ip)
    except Exception as exc:
        info["error"] = str(exc)[:120]
    for rtype, key in (("CNAME", "cname"), ("MX", "mx"), ("NS", "ns")):
        try:
            res = subprocess.run(
                ["dig", "+short", rtype, host], capture_output=True, text=True, timeout=6
            )
            vals = [x.strip().rstrip(".") for x in res.stdout.splitlines() if x.strip()]
            if rtype == "CNAME":
                info[key] = vals[0] if vals else ""
            else:
                info[key] = vals[:4]
        except Exception:
            pass
    return info


def tls_info(host: str, port: int = 443, timeout: float = 8.0) -> Dict[str, object]:
    info: Dict[str, object] = {"ok": False}
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                info["ok"] = True
                info["protocol"] = ssock.version()
                info["cipher"] = ssock.cipher()[0] if ssock.cipher() else ""
                not_after = cert.get("notAfter", "")
                info["not_after"] = not_after
                info["issuer"] = dict(x[0] for x in cert.get("issuer", []))
                info["subject"] = dict(x[0] for x in cert.get("subject", []))
                info["san"] = [v for k, v in cert.get("subjectAltName", []) if k == "DNS"][:20]
                try:
                    exp = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(
                        tzinfo=timezone.utc
                    )
                    info["days_left"] = (exp - datetime.now(timezone.utc)).days
                    info["expires_at"] = exp.isoformat()
                except Exception:
                    info["days_left"] = None
                info["alpn"] = ssock.selected_alpn_protocol() or ""
    except ssl.SSLCertVerificationError as exc:
        info["error"] = f"certificate verification failed: {exc.verify_message}"[:200]
    except Exception as exc:
        info["error"] = f"{type(exc).__name__}: {exc}"[:200]
    return info


def dns_txt(domain: str, record: str = "TXT") -> List[str]:
    try:
        res = subprocess.run(
            ["dig", "+short", record, domain], capture_output=True, text=True, timeout=6
        )
        return [x.strip().strip('"') for x in res.stdout.splitlines() if x.strip()]
    except Exception:
        return []


def email_auth(domain: str) -> Dict[str, object]:
    """SPF / DMARC / MX posture for the domain used on the site."""
    out: Dict[str, object] = {"spf": None, "dmarc": None, "mx": [], "dkim_hint": False}
    txt = dns_txt(domain)
    for rec in txt:
        if rec.lower().startswith("v=spf1"):
            out["spf"] = rec[:400]
            break
    dmarc = dns_txt("_dmarc." + domain)
    for rec in dmarc:
        if rec.lower().startswith("v=dmarc1"):
            out["dmarc"] = rec[:400]
            break
    try:
        res = subprocess.run(
            ["dig", "+short", "MX", domain], capture_output=True, text=True, timeout=6
        )
        out["mx"] = [x.strip() for x in res.stdout.splitlines() if x.strip()][:4]
    except Exception:
        pass
    return out
