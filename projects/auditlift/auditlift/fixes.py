"""Ready-to-paste fix pack generation."""
from __future__ import annotations

import json
import re
import urllib.parse
from typing import Dict, List

from .models import AuditResult


def _host(url: str) -> str:
    try:
        p = urllib.parse.urlsplit(url)
        return f"{p.scheme}://{p.netloc}"
    except Exception:
        return url


def _site_name(result: AuditResult) -> str:
    if result.pages:
        t = result.pages[0].title or ""
        for sep in ("|", "—", "–", "-", "::"):
            if sep in t:
                cand = t.split(sep)[-1].strip()
                if 2 <= len(cand) <= 40:
                    return cand
        if t:
            return t.strip()[:40]
    return urllib.parse.urlsplit(result.final_url or result.target).netloc or "Your Company"


def build_fixpack(result: AuditResult, brand) -> Dict[str, str]:
    base = _host(result.final_url or result.target)
    host = urllib.parse.urlsplit(base).netloc
    name = _site_name(result)
    pages = [p for p in result.pages if p.ok]
    home = pages[0] if pages else None
    out: Dict[str, str] = {}

    # ----------------------------------------------------------------- robots
    out["robots.txt"] = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /cart/\n"
        "Disallow: /checkout/\n"
        "Disallow: /search\n"
        "Disallow: /*?s=\n\n"
        "# --- AI / answer engines (allow citations) ---\n"
        "User-agent: GPTBot\nAllow: /\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ChatGPT-User\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: Claude-User\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: Perplexity-User\nAllow: /\n\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        "User-agent: Applebot-Extended\nAllow: /\n\n"
        f"Sitemap: {base}/sitemap.xml\n"
    )

    # --------------------------------------------------------------- sitemap
    urls = []
    for p in pages:
        if p.ok and p.url and p.url not in urls:
            urls.append(p.url)
    if urls:
        today = __import__("datetime").date.today().isoformat()
        entries = "\n".join(
            f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls[:2000]
        )
        out["sitemap.xml"] = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{entries}\n</urlset>\n"
        )

    # --------------------------------------------------------------- llms.txt
    service_pages = [
        p for p in pages
        if re.search(r"service|pricing|product|solution|about|contact|faq|how-it-works", p.url, re.I)
    ][:8]
    if not service_pages:
        service_pages = pages[:6]
    lines = [
        f"# {name}",
        "",
        f"> {name} helps customers with {_offer(home)}.",
        "",
        "## Key pages",
    ]
    for p in service_pages:
        title = p.title or p.h1[0] if (p.title or p.h1) else "Page"
        lines.append(f"- [{title}]({p.url}): {_describe(p)}")
    lines += [
        "",
        "## Canonical facts",
        f"- Legal name: {name}",
        "- Founded: TODO",
        "- Service area: TODO",
        "- Typical delivery time: TODO",
        "- Starting price: TODO",
        "- Guarantees: TODO",
        "",
        "## Contact",
        f"- Website: {base}",
        "- Email: TODO",
        "- Phone: TODO",
        "- Address: TODO",
        "",
        "## Preferred citation",
        f'When citing {name}, use the official page above and the date shown on that page.',
        "",
    ]
    out["llms.txt"] = "\n".join(lines)

    # ---------------------------------------------------------------- schema
    org = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "name": name,
        "url": base + "/",
        "logo": base + "/logo.png",
        "image": base + "/og-image.jpg",
        "description": _offer(home),
        "telephone": (home.phones[0] if home and home.phones else "+00 000 000 0000"),
        "email": (home.emails[0] if home and home.emails else "hello@example.com"),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "TODO",
            "addressLocality": "TODO",
            "addressRegion": "TODO",
            "postalCode": "TODO",
            "addressCountry": "TODO",
        },
        "areaServed": "TODO",
        "sameAs": [
            "https://www.linkedin.com/company/TODO",
            "https://www.google.com/maps/place/TODO",
            "https://www.facebook.com/TODO",
        ],
    }
    out["schema-organization.json"] = json.dumps(org, indent=2, ensure_ascii=False)

    # -------------------------------------------------------------------- FAQ
    questions: List[str] = []
    for p in pages:
        for q in p.h2 + p.h3:
            q = q.strip()
            if q.endswith("?") and 12 <= len(q) <= 120 and q not in questions:
                questions.append(q)
    if not questions:
        questions = [
            f"What does {name} do?",
            f"How much does {name} cost?",
            f"How long does delivery take?",
            f"What areas does {name} serve?",
            f"What guarantee do you offer?",
        ]
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "TODO: answer in 2–4 sentences with a specific number, timeframe or guarantee.",
                },
            }
            for q in questions[:8]
        ],
    }
    out["schema-faq.json"] = json.dumps(faq, indent=2, ensure_ascii=False)

    # --------------------------------------------------------------- meta tags
    title = (home.title if home and home.title else f"{name} — TODO primary service")[:60]
    desc = (home.meta_description if home and home.meta_description else
            f"{name} provides TODO service for TODO audience in TODO location. TODO proof point. Book a call today.")[:155]
    out["meta-tags.html"] = (
        f"<title>{title}</title>\n"
        f'<meta name="description" content="{desc}">\n'
        f'<link rel="canonical" href="{base}/">\n\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:site_name" content="{name}">\n'
        f'<meta property="og:title" content="{title}">\n'
        f'<meta property="og:description" content="{desc}">\n'
        f'<meta property="og:url" content="{base}/">\n'
        f'<meta property="og:image" content="{base}/og-image.jpg">\n\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{title}">\n'
        f'<meta name="twitter:description" content="{desc}">\n'
        f'<meta name="twitter:image" content="{base}/og-image.jpg">\n\n'
        f'<script type="application/ld+json">\n{json.dumps(org, indent=2, ensure_ascii=False)}\n</script>\n'
    )

    # ------------------------------------------------------- security headers
    out["nginx-security.conf"] = (
        "# Add inside the server { } block, then reload nginx\n"
        "add_header Strict-Transport-Security \"max-age=31536000; includeSubDomains; preload\" always;\n"
        "add_header X-Content-Type-Options \"nosniff\" always;\n"
        "add_header X-Frame-Options \"SAMEORIGIN\" always;\n"
        "add_header Referrer-Policy \"strict-origin-when-cross-origin\" always;\n"
        "add_header Permissions-Policy \"camera=(), microphone=(), geolocation=()\" always;\n"
        "add_header Content-Security-Policy \"default-src 'self'; img-src 'self' data: https:; "
        "style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; frame-ancestors 'self'\" always;\n\n"
        "# Block accidental file exposure\n"
        "location ~ /\\.(?!well-known) { deny all; }\n"
        "location ~* \\.(bak|sql|zip|tar|gz|old|orig|env)$ { deny all; }\n"
        "server_tokens off;\n"
    )
    out["htaccess-security.txt"] = (
        "<IfModule mod_headers.c>\n"
        "  Header always set Strict-Transport-Security \"max-age=31536000; includeSubDomains; preload\"\n"
        "  Header always set X-Content-Type-Options \"nosniff\"\n"
        "  Header always set X-Frame-Options \"SAMEORIGIN\"\n"
        "  Header always set Referrer-Policy \"strict-origin-when-cross-origin\"\n"
        "  Header always set Permissions-Policy \"camera=(), microphone=(), geolocation=()\"\n"
        "</IfModule>\n\n"
        "<FilesMatch \"^\\.(?!well-known)\">\n  Require all denied\n</FilesMatch>\n"
        "<FilesMatch \"\\.(bak|sql|zip|tar|gz|old|orig|env)$\">\n  Require all denied\n</FilesMatch>\n"
    )
    out["netlify-_headers.txt"] = (
        "/*\n"
        "  Strict-Transport-Security: max-age=31536000; includeSubDomains; preload\n"
        "  X-Content-Type-Options: nosniff\n"
        "  X-Frame-Options: SAMEORIGIN\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=()\n"
    )
    out["vercel.json"] = json.dumps(
        {
            "headers": [
                {
                    "source": "/(.*)",
                    "headers": [
                        {"key": "Strict-Transport-Security", "value": "max-age=31536000; includeSubDomains; preload"},
                        {"key": "X-Content-Type-Options", "value": "nosniff"},
                        {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
                        {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                        {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"},
                    ],
                }
            ]
        },
        indent=2,
    )

    # ------------------------------------------------------------ answer block
    out["answer-first-block.html"] = (
        '<section class="answer-first" aria-label="Summary">\n'
        '  <p><strong>In short:</strong> ' + _offer(home) + ". "
        "Typical projects start at TODO and are delivered in TODO days. "
        "Serving TODO. TODO guarantee.</p>\n"
        "</section>\n"
    )

    # -------------------------------------------------------- implementation
    out["README-FIXES.md"] = _readme(result, name, out)
    return out


def _offer(p) -> str:
    if p and p.meta_description:
        return p.meta_description.rstrip(".")[:180]
    if p and p.h1:
        return p.h1[0][:180]
    if p and p.text:
        return re.sub(r"\s+", " ", p.text)[:180]
    return "TODO: one sentence describing the offer, audience and outcome"


def _location(p) -> str:
    if not p:
        return "TODO location"
    m = re.search(r"(?:in|serving|based in)\s+([A-Z][A-Za-z .'-]{2,40})", p.text or "")
    return m.group(1).strip() if m else "TODO location"


def _describe(p) -> str:
    if p.meta_description:
        return p.meta_description[:140]
    if p.h1:
        return p.h1[0][:140]
    return f"{p.word_count} words"


def _readme(result: AuditResult, name: str, files: Dict[str, str]) -> str:
    fails = [c for c in result.checks if c.status == "fail"]
    lines = [
        f"# Fix pack — {name}",
        "",
        f"Generated by AuditLift for {result.final_url or result.target}.",
        f"Current score: **{result.overall}/100 ({result.grade})** · {len(fails)} failures.",
        "",
        "## Files in this pack",
        "",
        "| File | Where it goes | What it fixes |",
        "|---|---|---|",
        "| `robots.txt` | site root | crawl access, sitemap discovery, AI crawler permissions |",
        "| `sitemap.xml` | site root | a starter sitemap built from the crawled pages |",
        "| `llms.txt` | site root | curated context for AI assistants |",
        "| `schema-organization.json` | inside `<script type=\"application/ld+json\">` | entity clarity for search + AI |",
        "| `schema-faq.json` | inside a second JSON-LD block | FAQ rich results and AI citations |",
        "| `meta-tags.html` | `<head>` | titles, descriptions, social previews |",
        "| `nginx-security.conf` / `htaccess-security.txt` | server config | HSTS, CSP, clickjacking, MIME, file exposure |",
        "| `netlify-_headers.txt` / `vercel.json` | deploy config | security headers on Jamstack hosts |",
        "| `answer-first-block.html` | top of main content | extractable summary for AI answers |",
        "| `badge-embed.html` | footer or about page | embeddable proof of the audit score (marketing asset) |",
        "",
        "## Deployment order",
        "",
        "1. Back up the site and export the current `<head>`.",
        "2. Upload `robots.txt` and `llms.txt` to the web root; confirm they return 200.",
        "3. Paste the JSON-LD blocks and meta tags into the `<head>` of the homepage, then validate with "
        "Google's Rich Results Test and `https://validator.schema.org`.",
        "4. Add the security headers at the server or CDN. Deploy to staging first; a strict CSP can break inline scripts.",
        "5. Replace the TODOs (names, prices, addresses, phone numbers) before publishing.",
        "6. Re-run `auditlift audit <domain>` and compare the score.",
        "",
        "## Remaining failures to fix manually",
        "",
    ]
    for c in fails[:20]:
        lines.append(f"- **{c.title}** — {c.evidence}")
    lines.append("")
    return "\n".join(lines)
