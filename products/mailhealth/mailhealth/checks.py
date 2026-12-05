"""Email deliverability and domain-trust checks."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

from .dkim import DKIMInfo, assess as assess_dkim
from .dmarc import DMARCInfo, parse as parse_dmarc
from .dns import DNSData
from .spf import SPFInfo, parse as parse_spf

STATUS_SCORE = {"pass": 100.0, "warn": 55.0, "fail": 0.0, "info": 100.0}

CATEGORY_DEFS = [
    ("auth", "Authentication", 0.40, 55.0),
    ("enforce", "Policy enforcement", 0.20, 45.0),
    ("infra", "Infrastructure", 0.20, 55.0),
    ("rep", "Reputation & trust", 0.20, 50.0),
]


@dataclass
class Check:
    id: str
    category: str
    title: str
    status: str
    weight: float = 1.0
    evidence: str = ""
    why: str = ""
    fix: str = ""
    impact: int = 3
    effort: int = 2
    snippet: str = ""

    @property
    def score(self) -> float:
        return STATUS_SCORE.get(self.status, 100.0)

    @property
    def priority(self) -> int:
        return int(round(self.impact * 5 - self.effort * 2 + (5 if self.status == "fail" else 0)))


@dataclass
class Category:
    key: str
    name: str
    weight: float
    score: float
    benchmark: float
    checks: List[Check]

    @property
    def grade(self) -> str:
        return grade_for(self.score)


@dataclass
class Report:
    domain: str
    started_at: str
    duration_s: float
    checks: List[Check]
    categories: List[Category]
    overall: float
    grade: str
    data: DNSData
    spf: SPFInfo
    dmarc: DMARCInfo
    dkim: DKIMInfo
    provider: str = ""
    errors: List[str] = field(default_factory=list)
    meta: Dict[str, object] = field(default_factory=dict)

    @property
    def quick_wins(self) -> List[Check]:
        return sorted([c for c in self.checks if c.status in ("fail", "warn")],
                      key=lambda c: (-c.priority, c.effort))

    def category(self, key: str) -> Optional[Category]:
        return next((c for c in self.categories if c.key == key), None)


def grade_for(score: float) -> str:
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


def detect_provider(data: DNSData) -> str:
    hosts = " ".join(h.lower() for _, h in data.mx)
    if "google" in hosts or "googlemail" in hosts:
        return "Google Workspace"
    if "outlook" in hosts or "protection.outlook" in hosts or "microsoft" in hosts:
        return "Microsoft 365"
    if "zoho" in hosts:
        return "Zoho Mail"
    if "proton" in hosts:
        return "Proton Mail"
    if "proofpoint" in hosts or "ppe-hosted" in hosts:
        return "Proofpoint"
    if "mimecast" in hosts:
        return "Mimecast"
    if "amazonses" in hosts or "amazonaws" in hosts:
        return "Amazon SES"
    if "yandex" in hosts or "mail.ru" in hosts:
        return "Yandex / Mail.ru"
    if "qq.com" in hosts or "163.com" in hosts:
        return "Tencent / NetEase"
    return ""


def _spf_suggestion(data: DNSData) -> str:
    provider = detect_provider(data)
    includes = {
        "Google Workspace": "include:_spf.google.com",
        "Microsoft 365": "include:spf.protection.outlook.com",
        "Zoho Mail": "include:zoho.com",
        "Proton Mail": "include:_spf.protonmail.ch",
        "Amazon SES": "include:amazonses.com",
        "Yandex / Mail.ru": "include:_spf.yandex.net",
    }
    inc = includes.get(provider, "include:YOUR_MAIL_PROVIDER")
    return f"v=spf1 {inc} ~all"


def _dmarc_suggestion(domain: str) -> str:
    return f"v=DMARC1; p=none; rua=mailto:dmarc@{domain}; fo=1"


def run(domain: str, data: DNSData, duration_s: float = 0.0) -> Report:
    spf = parse_spf(data.spf)
    dmarc = parse_dmarc(data.dmarc)
    dkim = assess_dkim(data.dkim)
    provider = detect_provider(data)
    checks: List[Check] = []

    def C(cid, cat, title, status, weight, evidence, why, fix, impact=3, effort=2, snippet=""):
        checks.append(Check(cid, cat, title, status, weight, evidence, why, fix, impact, effort, snippet))

    null_mx = bool(data.mx) and all(host == "" for _, host in data.mx)
    no_mail_domain = null_mx and spf.present and spf.all_qualifier == "-"

    # ---------------------------------------------------------- authentication
    if not spf.present:
        C("spf.present", "auth", "SPF is published", "fail", 6,
          "No SPF record was found on the domain.",
          "Without SPF, receivers cannot tell which servers are allowed to send as the domain.",
          "Publish one SPF TXT record listing only the services that send mail.",
          4, 2, _spf_suggestion(data))
    elif spf.multiple:
        C("spf.present", "auth", "SPF is published", "fail", 6,
          f"{len(data.spf)} SPF records found; receivers treat this as a permanent error.",
          "Multiple SPF records break authentication for every message.",
          "Merge them into one record and remove the duplicates.",
          5, 2, _spf_suggestion(data))
    else:
        C("spf.present", "auth", "SPF is published", "pass", 6,
          f"SPF record: {spf.records[0][:180]}", "SPF is the first layer of sender authorisation.", "—")

    if spf.present:
        if spf.errors:
            C("spf.valid", "auth", "SPF syntax and lookup budget are valid", "fail", 5,
              "; ".join(spf.errors[:3]),
              "An invalid or over-complex SPF record produces a permerror and fails authentication.",
              "Fix the mechanism errors and keep DNS lookups at 10 or fewer.",
              4, 3, _spf_suggestion(data))
        elif spf.warnings:
            C("spf.valid", "auth", "SPF syntax and lookup budget are valid", "warn", 5,
              "; ".join(spf.warnings[:3]),
              "Warnings do not always break delivery, but they reduce predictability.",
              "Tighten the record and keep it under 10 lookups.",
              3, 2, _spf_suggestion(data))
        else:
            C("spf.valid", "auth", "SPF syntax and lookup budget are valid", "pass", 5,
              f"{spf.lookups} DNS lookup(s); record parses cleanly.", "A clean SPF is predictable.", "—")

        if spf.all_qualifier == "-":
            st, ev = "pass", "The record ends in `-all` (hard fail)."
        elif spf.all_qualifier == "~":
            st, ev = "warn", "The record ends in `~all` (soft fail)."
        elif spf.all_qualifier == "?":
            st, ev = "warn", "The record ends in `?all` (neutral)."
        elif spf.all_qualifier == "+":
            st, ev = "fail", "The record ends in `+all` — anyone can send as the domain."
        else:
            st, ev = "warn", "No `all` mechanism; the default is neutral."
        C("spf.all", "auth", "SPF has an explicit all policy", st, 5, ev,
          "The `all` mechanism tells receivers what to do with unauthorised senders.",
          "Use `-all` after confirming every legitimate sender is listed.", 4, 1,
          _spf_suggestion(data))

    if no_mail_domain:
        C("dkim.present", "auth", "DKIM signing keys are published", "info", 8,
          "No-mail domain (null MX, SPF -all): DKIM is not required.",
          "A domain that neither sends nor receives mail does not need signing keys.", "—")
    elif dkim.present:
        C("dkim.present", "auth", "DKIM signing keys are published", "pass", 8,
          f"Valid selectors: {', '.join(dkim.valid[:6])}.", "DKIM cryptographically signs messages and survives forwarding.", "—")
    else:
        C("dkim.present", "auth", "DKIM signing keys are published", "warn", 8,
          "No valid DKIM selector was found among common names.",
          "Without DKIM, DMARC alignment is weaker and forwarded mail breaks more often.",
          "Enable DKIM in the mail provider and publish the selector it gives you.",
          4, 3, "selector._domainkey.example.com TXT \"v=DKIM1; k=rsa; p=…\"")
    if dkim.weak:
        C("dkim.keys", "auth", "DKIM keys are strong", "warn", 4,
          f"Weak key(s): {', '.join(dkim.weak[:4])}.",
          "Keys below 1024 bits are increasingly rejected or distrusted.",
          "Rotate to a 2048-bit RSA key (or Ed25519 where supported).", 3, 2)
    elif dkim.revoked:
        C("dkim.keys", "auth", "DKIM keys are strong", "warn", 4,
          f"Revoked/empty key(s): {', '.join(dkim.revoked[:4])}.",
          "An empty p= record means the key was revoked; signing with it fails.",
          "Remove the stale selector or publish a valid key.", 3, 2)

    if dmarc.present and not dmarc.multiple:
        C("dmarc.present", "auth", "DMARC is published", "pass", 10,
          f"DMARC record: {dmarc.records[0][:180]}", "DMARC ties SPF and DKIM to the visible From domain.", "—")
    elif dmarc.multiple:
        C("dmarc.present", "auth", "DMARC is published", "fail", 10,
          f"{len(data.dmarc)} DMARC records found.", "Receivers ignore DMARC when multiple records exist.",
          "Keep one DMARC record and remove the others.", 5, 2, _dmarc_suggestion(domain))
    else:
        C("dmarc.present", "auth", "DMARC is published", "fail", 10,
          "No DMARC record at _dmarc." + domain,
          "Without DMARC, anyone can spoof the From address and receivers have no policy to apply.",
          "Start with p=none and reporting, then move to quarantine and reject.",
          5, 2, _dmarc_suggestion(domain))

    if dmarc.present and dmarc.rua:
        C("dmarc.reporting", "auth", "DMARC reporting is configured", "pass", 4,
          f"rua: {', '.join(dmarc.rua[:2])}", "Reports show which senders fail and what to fix.", "—")
    elif dmarc.present:
        C("dmarc.reporting", "auth", "DMARC reporting is configured", "warn", 4,
          "No rua= aggregate reporting address.",
          "Without reports you cannot see spoofing attempts or misconfigured senders.",
          "Add rua=mailto:dmarc@yourdomain (use a dedicated mailbox).", 3, 1,
          f"v=DMARC1; p=none; rua=mailto:dmarc@{domain}; fo=1")

    # ------------------------------------------------------------ enforcement
    if not dmarc.present:
        C("dmarc.policy", "enforce", "DMARC policy blocks spoofing", "fail", 10,
          "No DMARC policy exists.", "p=none is monitoring; only quarantine/reject stop spoofed mail.",
          "Move to p=quarantine, then p=reject after reviewing reports.", 5, 3,
          f"v=DMARC1; p=quarantine; pct=25; rua=mailto:dmarc@{domain}")
    elif dmarc.policy == "reject":
        C("dmarc.policy", "enforce", "DMARC policy blocks spoofing", "pass", 10,
          "p=reject", "Reject is the strongest DMARC policy.", "—")
    elif dmarc.policy == "quarantine":
        C("dmarc.policy", "enforce", "DMARC policy blocks spoofing", "warn", 10,
          "p=quarantine", "Quarantine sends suspicious mail to spam; reject blocks it outright.",
          "Move to p=reject once reports are clean.", 4, 2, f"v=DMARC1; p=reject; rua=mailto:dmarc@{domain}")
    elif dmarc.policy == "none":
        C("dmarc.policy", "enforce", "DMARC policy blocks spoofing", "warn", 10,
          "p=none (monitoring only)", "p=none does not stop anyone from spoofing the domain.",
          "Review reports, then move to quarantine and reject.", 5, 3,
          f"v=DMARC1; p=quarantine; rua=mailto:dmarc@{domain}")
    else:
        C("dmarc.policy", "enforce", "DMARC policy blocks spoofing", "fail", 10,
          "The DMARC policy is missing or invalid.", "Receivers cannot apply an enforcement policy.",
          "Set p=quarantine or p=reject.", 5, 2, f"v=DMARC1; p=quarantine; rua=mailto:dmarc@{domain}")

    if dmarc.present:
        if dmarc.pct >= 100:
            C("dmarc.pct", "enforce", "DMARC applies to all mail", "pass", 3, "pct=100", "Full coverage.", "—")
        else:
            C("dmarc.pct", "enforce", "DMARC applies to all mail", "warn", 3,
              f"pct={dmarc.pct}", "Partial rollout leaves a share of mail unprotected.",
              "Increase pct to 100 once reports are understood.", 3, 1,
              f"v=DMARC1; p=quarantine; pct=100; rua=mailto:dmarc@{domain}")
        strict = dmarc.adkim == "s" and dmarc.aspf == "s"
        C("dmarc.alignment", "enforce", "DMARC alignment is strict", "pass" if strict else "warn", 3,
          f"adkim={dmarc.adkim}, aspf={dmarc.aspf}",
          "Strict alignment makes spoofing with lookalike domains harder.",
          "Use adkim=s and aspf=s if your senders support it.", 2, 2)
        if dmarc.subdomain_policy in ("quarantine", "reject") or dmarc.policy in ("quarantine", "reject"):
            C("dmarc.subdomain", "enforce", "Subdomains are covered", "pass", 2,
              f"sp={dmarc.subdomain_policy or 'inherited'}", "Subdomains are a common spoofing path.", "—")
        else:
            C("dmarc.subdomain", "enforce", "Subdomains are covered", "warn", 2,
              "No explicit subdomain policy.", "Attackers often spoof unused subdomains.",
              "Add sp=reject once subdomains are inventoried.", 3, 1,
              f"v=DMARC1; p=reject; sp=reject; rua=mailto:dmarc@{domain}")

    # ----------------------------------------------------------- infrastructure
    if no_mail_domain:
        C("mx.present", "infra", "The domain is configured for mail", "info", 6,
          "Null MX and SPF -all: this domain intentionally does not send or receive mail.",
          "A null MX is correct for a domain that should never receive mail.", "—")
    elif not data.mx:
        C("mx.present", "infra", "The domain is configured for mail", "fail", 6,
          "No MX records found.", "Without MX, replies and bounce handling cannot work.",
          "Add the MX records provided by the mail host.", 5, 2,
          "example.com. MX 10 mail.provider.com.")
    elif null_mx:
        C("mx.present", "infra", "The domain is configured for mail", "warn", 6,
          "Null MX (0 .) but no SPF -all.", "The domain refuses mail; make that policy explicit.",
          "Either add real MX records or publish SPF -all and document the no-mail policy.", 3, 2)
    else:
        C("mx.present", "infra", "The domain is configured for mail", "pass", 6,
          "MX: " + ", ".join(f"{p} {h}" for p, h in data.mx[:4]),
          "MX records route inbound mail and bounces.", "—")

    if no_mail_domain:
        C("mta_sts", "infra", "MTA-STS protects inbound TLS", "info", 5,
          "No-mail domain: inbound TLS policy is not applicable.",
          "MTA-STS matters only for domains that receive mail.", "—")
    elif data.mta_sts:
        C("mta_sts", "infra", "MTA-STS protects inbound TLS", "pass", 5,
          f"MTA-STS TXT: {data.mta_sts[0][:140]}", "MTA-STS forces TLS and prevents downgrade attacks.", "—")
    else:
        C("mta_sts", "infra", "MTA-STS protects inbound TLS", "warn", 5,
          "No _mta-sts record.", "Without MTA-STS, inbound SMTP can be downgraded to plaintext.",
          "Publish the TXT record and the HTTPS policy file.", 3, 3,
          f"_mta-sts.{domain} TXT \"v=STSv1; id=20260101\"\nhttps://mta-sts.{domain}/.well-known/mta-sts.txt\nversion: STSv1\nmode: enforce\nmx: {data.mx[0][1] if data.mx and data.mx[0][1] else 'mail.provider.com'}\nmax_age: 86400")

    if no_mail_domain:
        C("tls_rpt", "infra", "TLS reporting is enabled", "info", 4,
          "No-mail domain: TLS reporting is not applicable.",
          "TLS-RPT matters only for domains that receive mail.", "—")
    elif data.tls_rpt:
        C("tls_rpt", "infra", "TLS reporting is enabled", "pass", 4,
          f"TLS-RPT: {data.tls_rpt[0][:140]}", "TLS-RPT shows TLS failures on inbound mail.", "—")
    else:
        C("tls_rpt", "infra", "TLS reporting is enabled", "warn", 4,
          "No _smtp._tls record.", "You cannot see when inbound TLS fails.",
          "Publish a TLS-RPT record with a reporting address.", 2, 1,
          f"_smtp._tls.{domain} TXT \"v=TLSRPTv1; rua=mailto:tlsrpt@{domain}\"")

    if data.ds:
        C("dnssec", "infra", "DNSSEC is enabled", "pass", 5,
          f"DS record present ({len(data.ds)}).", "DNSSEC prevents DNS spoofing of MX, SPF and DMARC.", "—")
    else:
        C("dnssec", "infra", "DNSSEC is enabled", "warn", 5,
          "No DS record at the parent zone.", "Without DNSSEC, DNS answers can be forged.",
          "Enable DNSSEC at the registrar and publish the DS record.", 3, 3)

    # ---------------------------------------------------------- reputation
    listed = {zone: ips for zone, ips in data.blacklists.items()}
    blocked = [e for e in data.errors if "refused" in e]
    if listed:
        detail = "; ".join(f"{z}: {', '.join(ips[:3])}" for z, ips in list(listed.items())[:3])
        C("blacklists", "rep", "Sending IPs are not blacklisted", "fail", 12,
          f"Listed: {detail}", "A single major blacklist can send all mail to spam.",
          "Request delisting, fix the cause (compromised account, bad list), then monitor.", 5, 3)
    elif blocked:
        C("blacklists", "rep", "Sending IPs are not blacklisted", "info", 12,
          "Blacklist queries were rate-limited by the provider; check manually.",
          "A clean result from a blocked query is not proof of a clean reputation.",
          "Re-check from a dedicated IP or a paid reputation service.", 3, 2)
    else:
        C("blacklists", "rep", "Sending IPs are not blacklisted", "pass", 12,
          f"Checked {len(DNSBL_ZONES)} DNSBL zones across the mail hosts and domain IPs.",
          "Blacklists are the fastest way to lose deliverability.", "—")

    if data.bimi:
        C("bimi", "rep", "BIMI brand mark is configured", "pass", 3,
          f"BIMI: {data.bimi[0][:140]}", "BIMI shows the logo in supporting inboxes.", "—")
    else:
        C("bimi", "rep", "BIMI brand mark is configured", "info", 3,
          "No BIMI record (optional).",
          "BIMI requires DMARC enforcement and a verified mark certificate.",
          "Consider BIMI after DMARC is at p=reject and the brand has a VMC.", 1, 3)

    age_days = _domain_age_days(data.whois_created)
    if age_days is None:
        C("domain_age", "rep", "The domain has sending history", "info", 5,
          "Domain creation date could not be parsed.", "New domains are treated with more suspicion.",
          "Warm up new domains slowly and authenticate from day one.", 2, 1)
    elif age_days < 30:
        C("domain_age", "rep", "The domain has sending history", "warn", 5,
          f"Registered {age_days} days ago.", "Very new domains have little reputation.",
          "Warm up volume gradually and keep bounces low.", 3, 2)
    else:
        C("domain_age", "rep", "The domain has sending history", "pass", 5,
          f"Registered {age_days} days ago.", "Domain age is a weak but real trust signal.", "—")

    # ------------------------------------------------------------- categories
    cats: List[Category] = []
    for key, name, weight, bench in CATEGORY_DEFS:
        group = [c for c in checks if c.category == key]
        if not group:
            continue
        total_w = sum(c.weight for c in group)
        score = sum(c.score * c.weight for c in group) / total_w if total_w else 100.0
        cats.append(Category(key, name, weight, round(score, 1), bench, group))
    active = sum(c.weight for c in cats)
    overall = sum(c.score * c.weight for c in cats) / active if active else 0.0
    report = Report(
        domain=domain,
        started_at=datetime.now(timezone.utc).isoformat(),
        duration_s=round(duration_s, 1),
        checks=checks,
        categories=cats,
        overall=round(overall, 1),
        grade=grade_for(overall),
        data=data,
        spf=spf,
        dmarc=dmarc,
        dkim=dkim,
        provider=provider,
        errors=data.errors,
    )
    return report


def _domain_age_days(created: str) -> Optional[int]:
    if not created:
        return None
    cleaned = created.strip().replace("/", "-")
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%d-%b-%Y", "%Y.%m.%d"):
        try:
            dt = datetime.strptime(cleaned[:19], fmt).replace(tzinfo=timezone.utc)
            return (datetime.now(timezone.utc) - dt).days
        except Exception:
            continue
    return None


# Imported late to avoid a circular import in tests that monkeypatch DNS.
from .dns import DNSBL_ZONES  # noqa: E402
