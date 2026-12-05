"""Privacy, consent and compliance checks."""
from __future__ import annotations

import re
from typing import List

from ..models import Check
from . import C, home, html_pages, short


def _links(site):
    out = []
    for p in html_pages(site):
        for l in p.links:
            out.append((l.href.lower(), " ".join([l.text.lower(), l.href.lower()])))
    return out


def run(site, opts) -> List[Check]:
    h = home(site)
    pages = html_pages(site)
    checks: List[Check] = []
    if not h:
        return checks
    links = _links(site)
    low = h.text.lower()

    def found(patterns) -> bool:
        for _href, text in links:
            for pat in patterns:
                if re.search(pat, text):
                    return True
        return False

    privacy = found([
        r"privacy", r"prywatn", r"polityka.{0,20}prywatno", r"rodo", r"ochrana.{0,12}osobn",
        r"политик\w*\s+конфиденциальност", r"персональн\w*\s+данн", r"datenschutz",
        r"confidentialit", r"privacidad", r"privacybeleid", r"gizlilik", r"personvern",
    ])
    terms = found([r"terms", r"tos\b", r"regulamin", r"warunki", r"условия", r"agb\b",
                   r"conditions", r"condiciones", r"algemene\s+voorwaarden", r"mentions\s+l[ée]gales"])
    cookie_policy = found([r"cookie", r"ciasteczk", r"куки", r"coockie"])
    a11y_stmt = found([r"accessibility", r"dostępno", r"доступност", r"barrierefrei",
                       r"accesibilidad", r"accessibilit", r"toegankelijk"])

    if privacy:
        st, ev = "pass", "Privacy policy link found."
    else:
        st, ev = "fail", "No privacy policy link found."
    checks.append(C(
        "comp.privacy", "compliance", "A privacy policy is published and linked", st, 2.2, ev,
        "A privacy policy is legally required in the EU/UK, California and most other markets, and "
        "payment providers reject sites without one.",
        "Publish a policy that names the data collected, purpose, legal basis, retention, processors and rights.",
        impact=5, effort=2,
        snippet='<a href="/privacy">Privacy Policy</a>',
    ))

    if terms:
        st, ev = "pass", "Terms of service link found."
    else:
        st, ev = "warn", "No terms of service link found."
    checks.append(C(
        "comp.terms", "compliance", "Terms of service are available", st, 1.0, ev,
        "Terms define liability, payment and cancellation rules and are required by most payment processors.",
        "Publish terms covering scope, payment, cancellation, liability and governing law.",
        impact=3, effort=2,
    ))

    trackers = sorted({t for p in pages for t in p.trackers})
    cmp = any(p.cmp_detected for p in pages)

    if cmp:
        st, ev = "pass", "Consent management platform detected."
    elif trackers:
        st, ev = "warn", (f"No consent layer was detected in the initial HTML, but {len(trackers)} tracker(s) "
                          f"are present: {', '.join(trackers[:5])}. Verify that they are gated until consent.")
    else:
        st, ev = "info", "No consent banner and no trackers detected."
    checks.append(C(
        "comp.cmp", "compliance", "A cookie/consent banner is present", st, 2.2, ev,
        "EU/UK rules require consent before non-essential cookies; regulators fine both the banner "
        "design and the absence of one.",
        "Add a consent banner that blocks non-essential scripts until the visitor opts in, with reject-as-easy-as-accept.",
        impact=5, effort=3,
        snippet='<script src="https://app.usercentrics.eu/browser-ui/latest/loader.js" async></script>',
    ))

    if trackers and not cmp:
        st, ev = "warn", f"Trackers present without a detected consent layer: {', '.join(trackers[:6])}."
    elif trackers and cmp:
        st, ev = "pass", f"Trackers present ({', '.join(trackers[:4])}) with a consent layer detected."
    elif not trackers:
        st, ev = "pass", "No third-party trackers detected on the homepage."
    else:
        st, ev = "info", "Consent state could not be determined."
    checks.append(C(
        "comp.trackers", "compliance", "Analytics and ads load only after consent", st, 2.0, ev,
        "Firing analytics or ad pixels before consent is one of the most common GDPR violations and "
        "a frequent source of complaints.",
        "Gate GA4, Meta Pixel and ad tags behind consent mode / the CMP; document the data flow.",
        impact=4, effort=4,
    ))

    if cookie_policy:
        st, ev = "pass", "Cookie policy link found."
    else:
        st, ev = "warn", "No dedicated cookie policy link."
    checks.append(C(
        "comp.cookie_policy", "compliance", "Cookies are explained in a dedicated policy", st, 0.8, ev,
        "A cookie policy lists every cookie, its purpose and lifetime — expected by regulators and enterprise buyers.",
        "List each cookie by name, provider, purpose and expiry, and link it from the banner.",
        impact=2, effort=3,
    ))

    if a11y_stmt:
        st, ev = "pass", "Accessibility statement link found."
    else:
        st, ev = "warn", "No accessibility statement found."
    checks.append(C(
        "comp.accessibility_statement", "compliance", "An accessibility statement is published", st, 0.5, ev,
        "Public-sector and enterprise buyers increasingly require an accessibility statement (EAA/EN 301 549).",
        "Publish a statement with conformance level, known gaps and a contact for accessibility issues.",
        impact=2, effort=2,
    ))

    ads = any("googleadservices" in p.html or "adsbygoogle" in p.html or "googlesyndication" in p.html for p in pages)
    if ads and not site.ads_txt:
        st, ev = "warn", "Advertising code detected but /ads.txt is missing."
    elif ads and site.ads_txt:
        st, ev = "pass", "Advertising detected and /ads.txt is published."
    else:
        st, ev = "info", "No advertising code detected."
    checks.append(C(
        "comp.ads_txt", "compliance", "Ad inventory is authorised (ads.txt)", st, 0.3, ev,
        "ads.txt prevents domain spoofing and unlocks demand from authorised ad buyers.",
        "Publish /ads.txt with the lines supplied by each ad network.",
        impact=1, effort=1,
    ))

    ccpa = bool(re.search(r"do not sell|ccpa|california privacy", h.text, re.I)) or found([r"do-not-sell", r"ccpa"])
    if ccpa:
        st, ev = "pass", "CCPA / “Do not sell” language found."
    else:
        st, ev = "info", "No CCPA-specific language (only required if California thresholds are met)."
    checks.append(C(
        "comp.ccpa", "compliance", "California privacy rights are addressed", st, 0.4, ev,
        "Businesses above CCPA thresholds must offer a “Do not sell or share” path.",
        "Add the link and honour Global Privacy Control signals if CCPA applies.",
        impact=2, effort=2,
    ))

    imprint = bool(re.search(r"impressum|imprint|legal notice|юридическ|dane firmy|nip\b|krs\b", h.text, re.I)) or found([r"impressum", r"imprint", r"legal-notice", r"dane-firmy"])
    if imprint:
        st, ev = "pass", "Legal imprint / company details found."
    else:
        st, ev = "info", "No imprint page (mandatory in DE/AT/CH; optional elsewhere)."
    checks.append(C(
        "comp.imprint", "compliance", "Company identity is disclosed", st, 0.4, ev,
        "EU rules (and buyer trust) require a legal identity, registration number and address.",
        "Add an imprint/legal page with the registered entity, number, address and contact.",
        impact=2, effort=2,
    ))

    if h.forms and not privacy:
        st, ev = "fail", "Forms collect data but no privacy notice is linked."
    elif h.forms:
        st, ev = "pass", "Forms are covered by a linked privacy policy."
    else:
        st, ev = "info", "No forms on the homepage."
    checks.append(C(
        "comp.form_consent", "compliance", "Forms include a privacy notice", st, 0.8, ev,
        "Collecting names and emails without a lawful basis and notice is a direct GDPR risk.",
        "Add a short consent line with a link to the privacy policy under every form.",
        impact=3, effort=1,
        snippet='<p class="consent">By submitting this form you agree to our <a href="/privacy">Privacy Policy</a>.</p>',
    ))

    return checks
