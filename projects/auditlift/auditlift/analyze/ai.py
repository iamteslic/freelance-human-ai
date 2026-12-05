"""AI / Generative Engine Optimisation (GEO) checks."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List

from ..extract import find_key
from ..models import Check
from . import C, home, html_pages, pct, short


def _org_node(site) -> Dict[str, Any]:
    for p in html_pages(site):
        for block in p.jsonld:
            found = _find_type(block, {"Organization", "LocalBusiness", "Corporation", "Store", "ProfessionalService"})
            if found:
                return found
    return {}


def _find_type(node: Any, types: set) -> Dict[str, Any]:
    if isinstance(node, dict):
        t = node.get("@type")
        names = [t] if isinstance(t, str) else (t or [])
        if any(n in types for n in names):
            return node
        for v in node.values():
            r = _find_type(v, types)
            if r:
                return r
    elif isinstance(node, list):
        for v in node:
            r = _find_type(v, types)
            if r:
                return r
    return {}


def _has_type(site, names: set) -> bool:
    for p in html_pages(site):
        if names.intersection(set(p.jsonld_types)):
            return True
    return False


def run(site, opts) -> List[Check]:
    h = home(site)
    pages = html_pages(site)
    checks: List[Check] = []
    if not h:
        return checks

    # ---------------------------------------------------------------- llms.txt
    llms = (site.llms_txt or "").strip()
    if llms.startswith("#") and len(llms) > 40 and ("](" in llms or "http" in llms):
        st, ev = "pass", f"llms.txt found ({len(llms):,} characters) and looks well formed."
    elif llms:
        st, ev = "warn", f"llms.txt found ({len(llms):,} characters) but lacks the expected heading/link structure."
    else:
        st, ev = "fail", "No /llms.txt file. AI agents have no curated map of the site."
    checks.append(C(
        "ai.llms_txt", "ai", "llms.txt gives AI agents a curated site map", st, 2.0, ev,
        "llms.txt is the emerging convention that tells AI assistants which pages and facts to use. "
        "It is cheap to publish and puts the business in control of its AI narrative.",
        "Publish /llms.txt with a one-paragraph company description, key pages, and canonical facts.",
        impact=4, effort=1,
        snippet=_llms_snippet(site),
    ))

    # ------------------------------------------------------------- llms-full
    if site.llms_full:
        st, ev = "pass", "llms-full.txt is available for deep context."
    elif site.llms_txt:
        st, ev = "warn", "llms.txt exists but llms-full.txt does not."
    else:
        st, ev = "info", "No llms-full.txt (optional)."
    checks.append(C(
        "ai.llms_full", "ai", "Extended AI context file (optional)", st, 0.4, ev,
        "llms-full.txt lets assistants ingest detailed product and policy content in one request.",
        "Publish /llms-full.txt with full service descriptions, pricing and FAQs.",
        impact=1, effort=2,
    ))

    # -------------------------------------------------------- crawler access
    rules = site.robots_ai or {}
    blocked = [k for k, v in rules.items() if v == "blocked"]
    allowed = [k for k, v in rules.items() if v == "allowed"]
    if not rules:
        st, ev = "warn", "AI crawler rules could not be determined (no robots.txt)."
    elif len(blocked) == 0:
        st, ev = "pass", f"No major AI crawler is blocked ({len(allowed)} explicitly allowed)."
    elif len(blocked) <= 2:
        st, ev = "warn", f"{len(blocked)} AI crawler(s) blocked: {', '.join(blocked)}."
    else:
        st, ev = "fail", f"{len(blocked)} AI crawlers blocked: {', '.join(blocked)}."
    detail = [f"{k}: {v}" for k, v in sorted(rules.items())]
    checks.append(C(
        "ai.crawler_access", "ai", "AI crawlers can read the site", st, 2.4, ev,
        "If GPTBot, ClaudeBot or PerplexityBot are disallowed, the business cannot be cited by those "
        "assistants — the fastest way to become invisible in AI answers.",
        "Allow the answer-engine crawlers you want citations from. Block only training bots if that is a "
        "deliberate policy choice.",
        impact=5, effort=1,
        snippet="User-agent: GPTBot\nAllow: /\n\nUser-agent: OAI-SearchBot\nAllow: /\n\nUser-agent: ClaudeBot\nAllow: /\n\nUser-agent: PerplexityBot\nAllow: /",
        details=detail,
    ))

    # ------------------------------------------------------------ rich schema
    has_org = _has_type(site, {"Organization", "LocalBusiness", "Corporation", "Store", "ProfessionalService"})
    rich = _has_type(site, {"FAQPage", "Article", "BlogPosting", "Product", "Service", "HowTo", "BreadcrumbList", "Review", "AggregateRating"})
    if has_org and rich:
        st, ev = "pass", "Organization-level and page-level schema are both present."
    elif has_org or rich:
        st, ev = "warn", "Only one layer of schema is present (" + ("organization" if has_org else "page-level") + ")."
    else:
        st, ev = "fail", "No business or page-level schema found."
    checks.append(C(
        "ai.schema_rich", "ai", "Schema covers the business and its offerings", st, 2.0, ev,
        "AI answers are assembled from extractable facts: who you are, what you sell, where you operate, "
        "what customers say. Schema is the machine-readable version of those facts.",
        "Add Organization/LocalBusiness plus Service, FAQPage, Article and Review schema where relevant.",
        impact=4, effort=2,
        snippet=_schema_snippet(site),
    ))

    # ---------------------------------------------------------------- entity
    org = _org_node(site)
    fields = {k: org.get(k) for k in ("name", "url", "logo", "sameAs", "description", "address", "telephone")}
    present = [k for k, v in fields.items() if v]
    if len(present) >= 5 and fields.get("sameAs"):
        st, ev = "pass", f"Organization entity is well defined ({', '.join(present)})."
    elif len(present) >= 3:
        st, ev = "warn", f"Organization entity is partial ({', '.join(present) or 'none'}; sameAs missing)."
    else:
        st, ev = "fail", "No complete Organization entity with name, url, logo and sameAs profiles."
    checks.append(C(
        "ai.entity", "ai", "The business is a clearly defined entity", st, 1.6, ev,
        "Assistants resolve brands through entities. name + url + logo + sameAs (LinkedIn, Wikipedia, "
        "Google Business Profile) is how they disambiguate you from competitors.",
        "Publish a complete Organization node with sameAs links to every official profile.",
        impact=4, effort=2,
    ))

    # ------------------------------------------------------------- Q&A content
    faq_page = _has_type(site, {"FAQPage", "QAPage"})
    qa_pages = [p for p in pages if p.has_faq_markers]
    if faq_page and qa_pages:
        st, ev = "pass", f"FAQPage schema plus question-based content on {len(qa_pages)} page(s)."
    elif qa_pages:
        st, ev = "warn", f"Question-based content found on {len(qa_pages)} page(s) but no FAQPage schema."
    else:
        st, ev = "fail", "No question-and-answer content detected."
    checks.append(C(
        "ai.qa_content", "ai", "Content answers real questions directly", st, 1.5, ev,
        "Answer engines quote passages that resolve a question in 2–4 sentences. FAQ blocks are the "
        "highest-yield format for AI citations.",
        "Add a FAQ section to each money page: the exact customer question as H2/H3 and a 40–80 word answer.",
        impact=4, effort=3,
    ))

    # --------------------------------------------------------- extractability
    lists = len(re.findall(r"<(?:ul|ol)\b", h.html, re.I))
    tables = len(re.findall(r"<table\b", h.html, re.I))
    semantic = sum([h.has_main, h.has_article, h.has_nav_tag, h.has_header_tag, h.has_footer_tag])
    if h.word_count >= 300 and semantic >= 3 and h.text_ratio >= 0.05:
        st, ev = "pass", f"{h.word_count} words, {semantic}/5 semantic landmarks, text ratio {h.text_ratio:.2f}."
    elif h.word_count >= 200:
        st, ev = "warn", f"{h.word_count} words, {semantic}/5 semantic landmarks, {lists} lists, {tables} tables."
    else:
        st, ev = "fail", f"Only {h.word_count} words in the raw HTML; content may depend on JavaScript."
    checks.append(C(
        "ai.extractability", "ai", "Content is readable without JavaScript", st, 1.5, ev,
        "Most AI crawlers do not execute heavy JavaScript. If the offer only exists in a browser, "
        "assistants cannot see it.",
        "Server-render or pre-render key copy, use semantic landmarks and keep critical facts in HTML.",
        impact=4, effort=3,
    ))

    # ----------------------------------------------------------- answer-first
    tldr = any(p.has_tldr for p in pages)
    if tldr:
        st, ev = "pass", "Answer-first summary markers found (TL;DR / key takeaways)."
    elif h.word_count > 400:
        st, ev = "warn", "No answer-first summary; key facts are buried in the page."
    else:
        st, ev = "warn", "No answer-first summary found."
    checks.append(C(
        "ai.answer_first", "ai", "Key facts appear in an answer-first block", st, 1.1, ev,
        "Extraction favours a short, self-contained summary near the top of the page.",
        "Add a 2–3 sentence “In short” block with the offer, audience, location and differentiator.",
        impact=3, effort=2,
        snippet='<p class="answer-first"><strong>In short:</strong> We provide … for … in …. '
                'Typical projects start at … and take ….</p>',
    ))

    # ----------------------------------------------------------- author trust
    authored = [p for p in pages if p.has_author]
    dated = [p for p in pages if p.published or p.modified]
    if authored and dated:
        st, ev = "pass", f"Author signals on {len(authored)} page(s), dates on {len(dated)}."
    elif authored or dated:
        st, ev = "warn", f"Partial trust signals: {len(authored)} authored, {len(dated)} dated page(s)."
    else:
        st, ev = "fail", "No author or publication-date signals detected."
    checks.append(C(
        "ai.author_trust", "ai", "Content shows authorship and dates", st, 1.2, ev,
        "E-E-A-T signals (author, dates, sources) are used by both Google and AI systems to decide what to cite.",
        "Add named authors with credentials, publish and update dates, and link to sources.",
        impact=3, effort=3,
    ))

    # -------------------------------------------------------------- freshness
    dates = []
    for p in pages:
        for raw in (p.modified, p.published):
            if not raw:
                continue
            try:
                clean = raw.replace("Z", "+00:00")
                dt = datetime.fromisoformat(clean[:25])
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                dates.append(dt)
            except Exception:
                pass
    if dates:
        newest = max(dates)
        days = (datetime.now(timezone.utc) - newest).days
        if days <= 540:
            st, ev = "pass", f"Newest content date is {days} days old."
        elif days <= 1095:
            st, ev = "warn", f"Newest content date is {days} days old."
        else:
            st, ev = "fail", f"Newest content date is {days} days old."
    else:
        days = None
        st, ev = "warn", "No machine-readable content dates found."
    checks.append(C(
        "ai.freshness", "ai", "Content is visibly maintained", st, 1.0, ev,
        "Stale content loses rankings and is rarely chosen for time-sensitive AI answers.",
        "Update key pages quarterly and expose dateModified in schema and on-page.",
        impact=3, effort=2,
    ))

    # --------------------------------------------------------- JS dependency
    js_size = int(site.resources.get("js_bytes") or 0)
    if h.word_count >= 400:
        st, ev = "pass", f"{h.word_count} words available in raw HTML; {js_size/1024:.0f} KB of JS measured."
    elif h.word_count >= 200:
        st, ev = "warn", f"Only {h.word_count} words in raw HTML; {js_size/1024:.0f} KB of JS measured."
    else:
        st, ev = "fail", f"Only {h.word_count} words in raw HTML with {js_size/1024:.0f} KB of JS — likely client-rendered."
    checks.append(C(
        "ai.js_dependency", "ai", "Critical content does not require JavaScript", st, 1.3, ev,
        "LLM crawlers and many bots fetch HTML only. JavaScript-rendered content is often invisible.",
        "Server-side render the homepage, service pages and pricing; test with JavaScript disabled.",
        impact=4, effort=4,
    ))

    # ------------------------------------------------------------ RSS / feed
    has_rss = any(x.get("hreflang") == "rss" for p in pages for x in p.hreflang)
    if has_rss:
        st, ev = "pass", "RSS/Atom feed discovered."
    else:
        st, ev = "warn", "No RSS/Atom feed found."
    checks.append(C(
        "ai.rss", "ai", "A feed makes updates easy to ingest", st, 0.3, ev,
        "Feeds give aggregators and monitoring agents a clean, dated stream of new content.",
        "Publish /feed.xml or /rss.xml and link it with rel=alternate.",
        impact=1, effort=2,
    ))

    # ------------------------------------------------------- citation ready
    authority = re.findall(
        r'href="(https?://[^"]*(?:wikipedia\.org|\.gov|\.edu|who\.int|europa\.eu|stats\.|gartner|mckinsey|harvard|nature\.com|sciencedirect)[^"]*)"',
        h.html, re.I,
    )
    nums = len(re.findall(r"\b\d{1,3}(?:[.,]\d+)?\s?(?:%|percent|x|k|m|bn|million|billion)\b", h.text, re.I))
    if len(authority) >= 2 or nums >= 8:
        st, ev = "pass", f"{len(authority)} authoritative outbound link(s), {nums} quantified claims."
    elif len(authority) >= 1 or nums >= 3:
        st, ev = "warn", f"{len(authority)} authoritative outbound link(s), {nums} quantified claims."
    else:
        st, ev = "fail", "No authoritative citations or quantified claims detected."
    checks.append(C(
        "ai.citation_ready", "ai", "Content contains citable facts and sources", st, 0.9, ev,
        "Answers are assembled from verifiable statements. Numbers, dates and named sources increase "
        "the chance of being quoted.",
        "Add specific numbers, timeframes and links to primary sources; attribute claims.",
        impact=3, effort=3,
    ))

    # ----------------------------------------------------------- contactability
    contact_pages = [p for p in pages if re.search(r"contact|about|team", p.url, re.I)]
    phones = [x for p in pages for x in p.phones]
    emails = [x for p in pages for x in p.emails]
    if (phones or emails) and contact_pages:
        st, ev = "pass", f"Contact details and {len(contact_pages)} contact/about page(s) found."
    elif phones or emails:
        st, ev = "warn", "Contact details found but no dedicated contact page."
    else:
        st, ev = "fail", "No phone number, email or contact page detected."
    checks.append(C(
        "ai.contact_entity", "ai", "Contact details are explicit", st, 0.7, ev,
        "Local and transactional queries need a verifiable NAP (name, address, phone) to be trusted.",
        "Show phone, email and address in the footer and on a dedicated contact page with schema.",
        impact=3, effort=1,
    ))

    # -------------------------------------------------------- brand coherence
    brand = (h.og.get("site_name") or "").strip()
    org_name = str(org.get("name") or "").strip()
    title_tokens = set(re.findall(r"[a-z0-9]{3,}", h.title.lower()))
    if brand and org_name:
        b = set(re.findall(r"[a-z0-9]{3,}", brand.lower()))
        o = set(re.findall(r"[a-z0-9]{3,}", org_name.lower()))
        overlap = bool(b & o) or b <= title_tokens
        st = "pass" if overlap else "warn"
        ev = f"og:site_name=“{brand}”, Organization.name=“{org_name}”."
    elif brand or org_name:
        st, ev = "warn", "Brand is declared in only one place (og:site_name or Organization schema)."
    else:
        st, ev = "fail", "No brand name in Open Graph or Organization schema."
    checks.append(C(
        "ai.brand_coherence", "ai", "Brand name is consistent across metadata", st, 0.5, ev,
        "Inconsistent naming splits the entity and makes the brand harder for AI to cite confidently.",
        "Use the exact same brand name in the title suffix, og:site_name and Organization.name.",
        impact=2, effort=1,
    ))

    return checks


def _llms_snippet(site) -> str:
    name = "Company Name"
    host = ""
    try:
        import urllib.parse

        host = urllib.parse.urlsplit(site.final_url).netloc
    except Exception:
        pass
    return (
        f"# {name}\n\n"
        f"> One sentence describing what {name} does, for whom, and where.\n\n"
        "## Key pages\n"
        f"- [Services](https://{host}/services): what we sell and who it is for\n"
        f"- [Pricing](https://{host}/pricing): packages and starting prices\n"
        f"- [About](https://{host}/about): team, credentials and years in business\n"
        f"- [Contact](https://{host}/contact): phone, email, address and hours\n"
        f"- [FAQ](https://{host}/faq): answers to the most common buying questions\n\n"
        "## Facts\n"
        "- Founded: YYYY\n- Service area: City, region\n- Typical delivery time: N days\n"
    )


def _schema_snippet(site) -> str:
    import urllib.parse

    host = urllib.parse.urlsplit(site.final_url).netloc
    name = (home(site).title.split("|")[0].split("—")[0].strip() if home(site) else "Company") or "Company"
    return (
        '<script type="application/ld+json">\n'
        "{\n"
        '  "@context": "https://schema.org",\n'
        '  "@type": "ProfessionalService",\n'
        f'  "name": "{name}",\n'
        f'  "url": "https://{host}/",\n'
        f'  "logo": "https://{host}/logo.png",\n'
        '  "description": "What you do, for whom, and the outcome you deliver.",\n'
        '  "telephone": "+00 000 000 0000",\n'
        '  "address": {"@type": "PostalAddress", "streetAddress": "…", "addressLocality": "…", '
        '"addressRegion": "…", "postalCode": "…", "addressCountry": "US"},\n'
        '  "sameAs": ["https://www.linkedin.com/company/…", "https://www.google.com/maps/place/…"]\n'
        "}\n</script>"
    )
