"""DNS collection for email-deliverability audits (no third-party DNS library)."""
from __future__ import annotations

import ipaddress
import re
import shutil
import socket
import subprocess
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

COMMON_DKIM_SELECTORS = [
    "default", "google", "selector1", "selector2", "k1", "s1", "s2", "mail", "dkim",
    "smtp", "mandrill", "amazonses", "pm", "zoho", "protonmail", "hubspot", "sendgrid",
    "mailchimp", "klaviyo", "resend", "everlytics", "cm", "sig1", "m1", "dkim1",
]

DNSBL_ZONES = [
    "zen.spamhaus.org",
    "bl.spamcop.net",
    "b.barracudacentral.org",
    "dnsbl-1.uceprotect.net",
]

MTA_STS_TXT = "_mta-sts"
TLS_RPT_TXT = "_smtp._tls"
BIMI_TXT = "default._bimi"
DMARC_TXT = "_dmarc"


@dataclass
class DNSData:
    domain: str
    mx: List[Tuple[int, str]] = field(default_factory=list)
    a: List[str] = field(default_factory=list)
    aaaa: List[str] = field(default_factory=list)
    ns: List[str] = field(default_factory=list)
    txt: Dict[str, List[str]] = field(default_factory=dict)
    ds: List[str] = field(default_factory=list)
    caa: List[str] = field(default_factory=list)
    spf: List[str] = field(default_factory=list)
    dmarc: List[str] = field(default_factory=list)
    dkim: Dict[str, List[str]] = field(default_factory=dict)
    mta_sts: List[str] = field(default_factory=list)
    tls_rpt: List[str] = field(default_factory=list)
    bimi: List[str] = field(default_factory=list)
    mx_ips: Dict[str, List[str]] = field(default_factory=dict)
    blacklists: Dict[str, List[str]] = field(default_factory=dict)
    whois_created: str = ""
    whois_registrar: str = ""
    errors: List[str] = field(default_factory=list)
    raw: Dict[str, str] = field(default_factory=dict)

    def txt_at(self, name: str) -> List[str]:
        return self.txt.get(name, [])


class Resolver:
    def __init__(self, timeout: int = 4) -> None:
        self.timeout = timeout
        self._cache: Dict[Tuple[str, str], List[str]] = {}

    def query(self, name: str, rtype: str) -> List[str]:
        key = (name.lower().rstrip("."), rtype.upper())
        if key in self._cache:
            return self._cache[key]
        if not shutil.which("dig"):
            return []
        lines: List[str] = []
        # Some local resolvers filter TXT/DNSBL answers. Fall back to public resolvers.
        for server in ("", "@1.1.1.1", "@8.8.8.8"):
            cmd = ["dig"]
            if server:
                cmd.append(server)
            cmd += ["+short", f"+time={self.timeout}", "+tries=1", rtype, name]
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=self.timeout + 4)
                lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
            except Exception:
                lines = []
            if lines:
                break
        self._cache[key] = lines
        return lines

    def txt_join(self, name: str) -> List[str]:
        """TXT records, with multi-string records joined."""
        raw = self.query(name, "TXT")
        records: List[str] = []
        current = ""
        for line in raw:
            if line.startswith('"'):
                part = line.strip('"')
                if current:
                    current += part
                else:
                    current = part
                if line.endswith('"') and not line.endswith('\\"'):
                    records.append(current)
                    current = ""
            else:
                records.append(line.strip('"'))
        if current:
            records.append(current)
        return [r.replace('" "', "") for r in records if r]

    def mx(self, name: str) -> List[Tuple[int, str]]:
        out = []
        for line in self.query(name, "MX"):
            parts = line.split()
            if len(parts) >= 2 and parts[0].isdigit():
                out.append((int(parts[0]), parts[1].rstrip(".")))
        out.sort(key=lambda x: x[0])
        return out

    def ips(self, name: str) -> List[str]:
        ips = []
        for line in self.query(name, "A"):
            try:
                ipaddress.ip_address(line)
                ips.append(line)
            except ValueError:
                pass
        return ips


def collect(domain: str, resolve: bool = True, check_blacklists: bool = True) -> DNSData:
    domain = domain.strip().lower().rstrip(".")
    data = DNSData(domain=domain)
    r = Resolver()
    data.raw["ns"] = "; ".join(r.query(domain, "NS"))
    data.mx = r.mx(domain)
    data.a = r.ips(domain)
    data.ns = [x.rstrip(".") for x in r.query(domain, "NS")]
    data.txt["@"] = r.txt_join(domain)
    data.spf = [t for t in data.txt["@"] if t.lower().startswith("v=spf1")]
    data.dmarc = [t for t in r.txt_join(f"{DMARC_TXT}.{domain}") if t.lower().startswith("v=dmarc1")]
    data.mta_sts = [t for t in r.txt_join(f"{MTA_STS_TXT}.{domain}") if "v=stsv1" in t.lower()]
    data.tls_rpt = [t for t in r.txt_join(f"{TLS_RPT_TXT}.{domain}") if "v=tlsrptv1" in t.lower()]
    data.bimi = [t for t in r.txt_join(f"{BIMI_TXT}.{domain}") if t.lower().startswith("v=bimi1")]
    data.ds = r.query(domain, "DS")
    data.caa = r.query(domain, "CAA")

    for selector in COMMON_DKIM_SELECTORS:
        name = f"{selector}._domainkey.{domain}"
        recs = [t for t in r.txt_join(name) if "p=" in t.lower()]
        valid = []
        for rec in recs:
            m = re.search(r"p\s*=\s*([A-Za-z0-9+/=]+)", rec)
            # A wildcard "v=DKIM1; p=" means revoked / no key: do not count it.
            if m and len(m.group(1)) >= 32:
                valid.append(rec)
        if valid:
            data.dkim[selector] = valid

    if resolve:
        hosts = [host for _, host in data.mx]
        if not hosts and data.a:
            hosts = [domain]
        for host in hosts[:8]:
            ips = r.ips(host)
            if ips:
                data.mx_ips[host] = ips
        if check_blacklists:
            data.blacklists = check_dnsbl(data)

    data.whois_created, data.whois_registrar = whois_info(domain)
    return data


def check_dnsbl(data: DNSData) -> Dict[str, List[str]]:
    """Return zone -> listed IPs (only IPv4). Handles 'query blocked' codes separately."""
    seen: Dict[str, List[str]] = {}
    ips = []
    for values in data.mx_ips.values():
        ips.extend(v for v in values if ":" not in v)
    ips.extend(v for v in data.a if ":" not in v)
    ips = list(dict.fromkeys(ips))[:6]
    r = Resolver(timeout=3)
    for ip in ips:
        rev = ".".join(reversed(ip.split(".")))
        for zone in DNSBL_ZONES:
            answers = r.query(f"{rev}.{zone}", "A")
            for answer in answers:
                if answer.startswith("127.255.255."):
                    data.errors.append(f"{zone} refused the query (public-resolver limit)")
                    continue
                if answer.startswith("127.0.0."):
                    seen.setdefault(zone, []).append(ip)
    return seen


def whois_info(domain: str) -> Tuple[str, str]:
    """Domain creation date and registrar via RDAP (fallback: whois binary)."""
    try:
        import requests

        r = requests.get(f"https://rdap.org/domain/{domain}", timeout=10,
                         headers={"Accept": "application/rdap+json", "User-Agent": "MailHealth/0.1"})
        if r.status_code == 200:
            data = r.json()
            created = ""
            for event in data.get("events", []):
                if str(event.get("eventAction", "")).lower() in ("registration", "registered"):
                    created = str(event.get("eventDate", ""))[:40]
                    break
            registrar = ""
            for entity in data.get("entities", []):
                roles = [str(x).lower() for x in entity.get("roles", [])]
                if "registrar" in roles:
                    vcard = entity.get("vcardArray") or []
                    if len(vcard) > 1:
                        for item in vcard[1]:
                            if item and item[0] == "fn":
                                registrar = str(item[3])[:80]
                                break
            if created or registrar:
                return created, registrar
    except Exception:
        pass
    if not shutil.which("whois"):
        return "", ""
    try:
        res = subprocess.run(["whois", domain], capture_output=True, text=True, timeout=12)
        text = res.stdout
        created = ""
        for pat in (
            r"(?im)^\s*(?:creation date|created|created on|registered on|registration time)\s*:\s*(.+)$",
            r"(?im)^\s*domain registration date\s*:\s*(.+)$",
        ):
            m = re.search(pat, text)
            if m:
                created = m.group(1).strip()[:40]
                break
        registrar = ""
        m = re.search(r"(?im)^\s*registrar\s*:\s*(.+)$", text)
        if m:
            registrar = m.group(1).strip()[:80]
        return created, registrar
    except Exception:
        return "", ""


def valid_domain(domain: str) -> bool:
    domain = domain.strip().lower().rstrip(".")
    if not domain or len(domain) > 253 or "." not in domain:
        return False
    if " " in domain or "/" in domain:
        return False
    return bool(re.match(r"^(?!-)[a-z0-9-]{1,63}(?<!-)(\.(?!-)[a-z0-9-]{1,63}(?<!-))+$", domain))


def normalise_domain(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"^https?://", "", value)
    value = value.split("/")[0].split(":")[0]
    return value.rstrip(".")
