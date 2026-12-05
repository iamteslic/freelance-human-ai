"""Security, trust and email-deliverability checks."""
from __future__ import annotations

import re
import urllib.parse
from typing import List

from ..models import Check
from . import C, home, html_pages, short

HEADER_SNIPPETS = {
    "hsts": "Strict-Transport-Security: max-age=31536000; includeSubDomains; preload",
    "csp": "Content-Security-Policy: default-src 'self'; img-src 'self' data: https:; script-src 'self'",
    "xcto": "X-Content-Type-Options: nosniff",
    "frame": "X-Frame-Options: SAMEORIGIN",
    "referrer": "Referrer-Policy: strict-origin-when-cross-origin",
    "permissions": "Permissions-Policy: camera=(), microphone=(), geolocation=()",
}


def run(site, opts) -> List[Check]:
    h = home(site)
    checks: List[Check] = []
    if not h:
        return checks
    headers = {k.lower(): v for k, v in (h.headers or {}).items()}
    https = (h.final_url or h.url or "").startswith("https://")

    # ------------------------------------------------------------------ HTTPS
    if https and not site.http_fallback:
        st, ev = "pass", "The site is served over HTTPS."
    else:
        st, ev = "fail", "The site is not consistently served over HTTPS."
    checks.append(C(
        "sec.https", "security", "HTTPS is enforced", st, 3.0, ev,
        "Without HTTPS browsers show “Not secure”, payments are impossible and search rankings suffer.",
        "Install a TLS certificate (Let's Encrypt is free) and 301-redirect all HTTP traffic to HTTPS.",
        impact=5, effort=2,
        snippet="server {\n  listen 80;\n  return 301 https://$host$request_uri;\n}",
    ))

    # ------------------------------------------------------------------- HSTS
    if "strict-transport-security" in headers:
        val = headers["strict-transport-security"]
        if re.search(r"max-age=(\d+)", val) and int(re.search(r"max-age=(\d+)", val).group(1)) >= 15552000:
            st, ev = "pass", f"HSTS is enforced: {short(val, 90)}."
        else:
            st, ev = "warn", f"HSTS is present but weak: {short(val, 80)}."
    else:
        st, ev = "fail", "No Strict-Transport-Security header."
    checks.append(C(
        "sec.hsts", "security", "HSTS forces HTTPS", st, 1.8, ev,
        "HSTS tells browsers to never use plain HTTP again, closing downgrade and cookie-theft attacks.",
        "Add the header after confirming every subdomain supports HTTPS; start with a short max-age.",
        impact=4, effort=1,
        snippet=HEADER_SNIPPETS["hsts"],
    ))

    # -------------------------------------------------------------------- CSP
    csp = headers.get("content-security-policy", "")
    if csp and len(csp) > 20:
        if "'unsafe-inline'" in csp or "'unsafe-eval'" in csp:
            st, ev = "warn", f"CSP present but allows unsafe-inline/unsafe-eval: {short(csp, 90)}."
        else:
            st, ev = "pass", f"Content-Security-Policy present ({len(csp)} characters)."
    else:
        st, ev = "fail", "No Content-Security-Policy header."
    checks.append(C(
        "sec.csp", "security", "A Content-Security-Policy limits script injection", st, 2.0, ev,
        "CSP is the strongest browser-side defence against injected scripts and card-skimming malware.",
        "Roll out a report-only CSP first, then enforce it; avoid unsafe-inline by moving scripts to files.",
        impact=4, effort=4,
        snippet=HEADER_SNIPPETS["csp"],
    ))

    # -------------------------------------------------------------- X-CTO etc.
    if headers.get("x-content-type-options", "").lower() == "nosniff":
        st, ev = "pass", "X-Content-Type-Options: nosniff is set."
    else:
        st, ev = "fail", "Missing X-Content-Type-Options: nosniff."
    checks.append(C(
        "sec.xcto", "security", "MIME sniffing is disabled", st, 0.9, ev,
        "Without nosniff, browsers may execute an uploaded file as a script.",
        "Add the header at the server or CDN.",
        impact=2, effort=1,
        snippet=HEADER_SNIPPETS["xcto"],
    ))

    xfo = headers.get("x-frame-options", "").lower()
    if xfo or "frame-ancestors" in csp:
        st, ev = "pass", "Clickjacking protection is configured."
    else:
        st, ev = "fail", "No X-Frame-Options or frame-ancestors directive."
    checks.append(C(
        "sec.frame", "security", "Clickjacking is blocked", st, 0.9, ev,
        "Without frame protection, an attacker can overlay the site in an invisible iframe and steal clicks.",
        "Send X-Frame-Options: SAMEORIGIN or CSP frame-ancestors 'self'.",
        impact=2, effort=1,
        snippet=HEADER_SNIPPETS["frame"],
    ))

    if headers.get("referrer-policy"):
        st, ev = "pass", f"Referrer-Policy: {headers['referrer-policy']}."
    else:
        st, ev = "warn", "No Referrer-Policy header."
    checks.append(C(
        "sec.referrer", "security", "Referrer data is limited", st, 0.5, ev,
        "Default referrer behaviour can leak URLs and query strings to third parties.",
        "Send Referrer-Policy: strict-origin-when-cross-origin.",
        impact=1, effort=1,
        snippet=HEADER_SNIPPETS["referrer"],
    ))

    if headers.get("permissions-policy"):
        st, ev = "pass", f"Permissions-Policy is present ({short(headers['permissions-policy'], 70)})."
    else:
        st, ev = "warn", "No Permissions-Policy header."
    checks.append(C(
        "sec.permissions", "security", "Powerful browser features are restricted", st, 0.4, ev,
        "Explicitly disabling camera, microphone and geolocation reduces the blast radius of a compromise.",
        "Send a Permissions-Policy that disables features the site does not use.",
        impact=1, effort=1,
        snippet=HEADER_SNIPPETS["permissions"],
    ))

    # -------------------------------------------------------------------- TLS
    tls = site.tls or {}
    if tls.get("ok"):
        days = tls.get("days_left")
        if days is None:
            st, ev = "pass", "TLS certificate is valid."
        elif days >= 21:
            st, ev = "pass", f"TLS certificate valid for {days} more days ({tls.get('issuer', {}).get('organizationName', 'issuer')})."
        elif days >= 7:
            st, ev = "warn", f"TLS certificate expires in {days} days."
        else:
            st, ev = "fail", f"TLS certificate expires in {days} days."
    else:
        st, ev = "fail", f"TLS certificate problem: {short(str(tls.get('error', 'unknown')), 100)}."
    checks.append(C(
        "sec.tls", "security", "The TLS certificate is valid and not expiring", st, 1.4, ev,
        "An expired certificate blocks every visitor with a full-page browser warning.",
        "Renew automatically (Let's Encrypt/ACME) and monitor expiry.",
        impact=5, effort=1,
    ))

    # -------------------------------------------------------------------- SPF
    ea = site.email_auth or {}
    spf = ea.get("spf")
    if spf:
        if spf.count(" include:") + spf.count(" ip4:") > 10:
            st, ev = "warn", f"SPF has many lookups and may exceed the 10-lookup limit: {short(spf, 90)}."
        else:
            st, ev = "pass", f"SPF record found: {short(spf, 90)}."
    else:
        st, ev = "fail", "No SPF record for the domain."
    checks.append(C(
        "sec.spf", "security", "SPF authorises the sending mail servers", st, 1.0, ev,
        "Without SPF, anyone can forge email from the domain — a direct route to phishing and brand damage.",
        "Publish a single v=spf1 record listing only the services that send mail, ending in -all.",
        impact=3, effort=2,
        snippet=f"v=spf1 include:_spf.google.com ~all",
    ))

    # ------------------------------------------------------------------ DMARC
    dmarc = ea.get("dmarc")
    if dmarc:
        policy = re.search(r"\bp\s*=\s*(\w+)", dmarc, re.I)
        pol = policy.group(1).lower() if policy else "none"
        if pol in ("quarantine", "reject"):
            st, ev = "pass", f"DMARC policy is {pol}: {short(dmarc, 90)}."
        else:
            st, ev = "warn", f"DMARC exists but policy is {pol} (monitoring only)."
    else:
        st, ev = "fail", "No DMARC record."
    checks.append(C(
        "sec.dmarc", "security", "DMARC protects the domain from spoofing", st, 1.4, ev,
        "DMARC tells inboxes what to do with forged mail; without it, invoices and support emails are spoofable.",
        "Publish _dmarc with p=quarantine (then p=reject), rua reporting and SPF/DKIM alignment.",
        impact=4, effort=2,
        snippet="v=DMARC1; p=quarantine; rua=mailto:dmarc@example.com; pct=100",
    ))

    # -------------------------------------------------------------- exposures
    exposures = site.meta.get("exposures") or []
    if exposures:
        st, ev = "fail", "Publicly reachable sensitive paths: " + ", ".join(exposures) + "."
    else:
        st, ev = "pass", "No common sensitive files were publicly reachable."
    checks.append(C(
        "sec.exposed", "security", "No sensitive files are publicly exposed", st, 2.4, ev,
        "A reachable .env or .git directory can leak database passwords, API keys and full source code.",
        "Block dotfiles and backup archives at the server, rotate any exposed secret, and redeploy.",
        impact=5, effort=2,
        snippet="# nginx\nlocation ~ /\\.(?!well-known) { deny all; }\nlocation ~* \\.(bak|sql|zip|tar|gz|old|orig)$ { deny all; }",
    ))

    # --------------------------------------------------------------- security.txt
    if site.security_txt:
        st, ev = "pass", "security.txt is published."
    else:
        st, ev = "warn", "No /.well-known/security.txt."
    checks.append(C(
        "sec.security_txt", "security", "A security contact is published", st, 0.3, ev,
        "security.txt gives researchers a private channel before they disclose publicly.",
        "Publish /.well-known/security.txt with Contact, Expires and Preferred-Languages.",
        impact=1, effort=1,
        snippet="Contact: mailto:security@example.com\nExpires: 2027-12-31T00:00:00.000Z\nPreferred-Languages: en",
    ))

    # ------------------------------------------------------- server disclosure
    leaked = []
    for key in ("server", "x-powered-by", "x-aspnet-version", "x-generator"):
        val = headers.get(key, "")
        if val and re.search(r"\d+\.\d+", val):
            leaked.append(f"{key}: {val}")
    if not leaked:
        st, ev = "pass", "No version numbers disclosed in response headers."
    else:
        st, ev = "warn", "Version disclosure: " + "; ".join(leaked) + "."
    checks.append(C(
        "sec.server_disclosure", "security", "Server software versions are hidden", st, 0.4, ev,
        "Version banners let attackers match known exploits to the exact stack.",
        "Disable server tokens and remove X-Powered-By headers.",
        impact=1, effort=1,
        snippet="server_tokens off;\n# nginx: proxy_hide_header X-Powered-By;",
    ))

    # ----------------------------------------------------------- mixed content
    if https:
        mixed = re.findall(r'(?:src|href)="(http://[^"]+)"', h.html, re.I)
        mixed = [m for m in mixed if "http://" in m and not m.startswith("http://localhost")]
        if not mixed:
            st, ev = "pass", "No mixed HTTP resources on the HTTPS page."
        else:
            st, ev = "warn", f"{len(mixed)} HTTP resource(s) on an HTTPS page, e.g. {short(mixed[0], 70)}."
    else:
        st, ev = "info", "Mixed content not applicable without HTTPS."
    checks.append(C(
        "sec.mixed_content", "security", "No insecure resources on secure pages", st, 0.8, ev,
        "Mixed content triggers browser warnings and can be blocked outright.",
        "Serve every script, stylesheet, image and font over HTTPS (or protocol-relative → absolute HTTPS).",
        impact=2, effort=2,
    ))

    # --------------------------------------------------------------- cookies
    cookie = str((site.meta or {}).get("set_cookie") or "")
    if cookie:
        missing = []
        if "secure" not in cookie.lower():
            missing.append("Secure")
        if "httponly" not in cookie.lower():
            missing.append("HttpOnly")
        if "samesite" not in cookie.lower():
            missing.append("SameSite")
        if missing:
            st, ev = "warn", "Cookies set without: " + ", ".join(missing) + "."
        else:
            st, ev = "pass", "Cookies use Secure, HttpOnly and SameSite."
    else:
        st, ev = "info", "No cookies were set on the homepage."
    checks.append(C(
        "sec.cookies", "security", "Cookies use secure attributes", st, 0.6, ev,
        "Missing Secure/HttpOnly/SameSite flags expose session cookies to interception and XSS.",
        "Set Secure, HttpOnly and SameSite=Lax (or Strict) on every cookie.",
        impact=2, effort=1,
        snippet="Set-Cookie: session=…; Secure; HttpOnly; SameSite=Lax; Path=/",
    ))

    # ------------------------------------------------------------ form actions
    forms = re.findall(r"<form\b[^>]*>", h.html, re.I)
    bad_forms = [f for f in forms if re.search(r'action="http://', f, re.I)]
    if not forms:
        st, ev = "info", "No forms on the homepage."
    elif bad_forms:
        st, ev = "fail", f"{len(bad_forms)} form(s) post over plain HTTP."
    else:
        st, ev = "pass", f"{len(forms)} form(s) submit securely."
    checks.append(C(
        "sec.forms", "security", "Forms submit over HTTPS", st, 0.6, ev,
        "A form posting over HTTP exposes personal data and payments to interception.",
        "Point every form action at an HTTPS endpoint.",
        impact=4, effort=1,
    ))

    # ------------------------------------------------------- API keys in HTML
    key_patterns = {
        "Google API key": r"AIza[0-9A-Za-z\-_]{35}",
        "Stripe secret key": r"sk_live_[0-9A-Za-z]{20,}",
        "AWS access key": r"AKIA[0-9A-Z]{16}",
        "Private key block": r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----",
        "Slack token": r"xox[baprs]-[0-9A-Za-z\-]{10,}",
    }
    hits = []
    for label, pat in key_patterns.items():
        if re.search(pat, h.html):
            hits.append(label)
    if hits:
        st, ev = "warn", "Possible secrets in page source: " + ", ".join(hits) + " (verify whether they are restricted public keys)."
    else:
        st, ev = "pass", "No obvious API keys or private keys in the homepage source."
    checks.append(C(
        "sec.secrets", "security", "No secrets leak into page source", st, 1.2, ev,
        "A single leaked live key can drain an ad account or expose customer data.",
        "Move secrets server-side, restrict keys by referrer/IP, and rotate anything exposed.",
        impact=5, effort=2,
    ))

    return checks
