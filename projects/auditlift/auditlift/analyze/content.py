"""Content, conversion and clarity checks."""
from __future__ import annotations

import re
from typing import List

from ..extract import soup_of, text_of
from ..models import Check
from . import C, home, html_pages, pct, short

CTA_WORDS = (
    "contact", "get started", "get a quote", "request", "book", "call", "buy", "order",
    "start", "try", "demo", "free", "consultation", "schedule", "apply", "subscribe",
    "sign up", "download", "shop now", "add to cart", "send", "talk to", "hire",
    "заказать", "связаться", "оставить заявку", "купить", "записаться", "получить",
    "besuchen", "angebot", "kontakt", "kaufen", "buchen", "solicitar", "contactar", "comprar",
)
TRUST_WORDS = (
    "testimonial", "review", "case study", "client", "customer", "trusted", "award",
    "certified", "guarantee", "warranty", "years of experience", "rating", "stars",
    "featured in", "as seen in", "partners", "portfolio", "before and after",
    "отзыв", "кейс", "клиент", "гарант", "сертификат", "лет опыта", "партнёр",
    "bewertung", "kunden", "garantie", "opinia", "opinie", "klienci", "gwarancja",
    "referencje", "zaufali", "certyfikat", "nagroda", "laureat", "polecany",
    "pacjenci", "lat doświadczenia", "zadowolonych", "oceny", "recenzje",
    "référence", "avis", "klanten", "garantie", "beoordeling",
)
GENERIC_H1 = (
    "welcome", "home", "homepage", "we are", "about us", "our company", "hello",
    "добро пожаловать", "главная", "о нас", "willkommen", "startseite",
)


def syllables(word: str) -> int:
    word = re.sub(r"[^a-z]", "", word.lower())
    if not word:
        return 0
    if len(word) <= 3:
        return 1
    word = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", word)
    word = re.sub(r"^y", "", word)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", word)))


def readability(text: str) -> dict:
    words = re.findall(r"[A-Za-z][A-Za-z'’-]*", text)
    if len(words) < 60:
        return {"ok": False, "words": len(words)}
    sentences = max(1, len(re.findall(r"[.!?]+(?:\s|$)", text)))
    syl = sum(syllables(w) for w in words)
    fre = 206.835 - 1.015 * (len(words) / sentences) - 84.6 * (syl / len(words))
    return {"ok": True, "score": round(fre, 1), "words": len(words), "sentences": sentences}


def run(site, opts) -> List[Check]:
    h = home(site)
    pages = html_pages(site)
    checks: List[Check] = []
    if not h:
        return checks
    soup = soup_of(h.html)
    low = h.text.lower()

    # ------------------------------------------------------------ value prop
    h1 = h.h1[0] if h.h1 else ""
    generic = any(h1.lower().strip().startswith(g) for g in GENERIC_H1)
    if h1 and 15 <= len(h1) <= 110 and not generic:
        st, ev = "pass", f"H1 communicates a specific offer: “{short(h1, 100)}”."
    elif h1 and not generic:
        st, ev = "warn", f"H1 is too short or too long ({len(h1)} chars): “{short(h1, 90)}”."
    elif h1:
        st, ev = "fail", f"H1 is generic: “{short(h1, 80)}”."
    else:
        st, ev = "fail", "No H1 to communicate the value proposition."
    checks.append(C(
        "content.value_prop", "content", "The hero states a specific outcome", st, 2.2, ev,
        "Visitors decide in seconds whether they are in the right place. Specificity beats slogans.",
        "Rewrite the H1 as: outcome + audience + differentiator, e.g. “Same-day dental implants in Austin”.",
        impact=5, effort=2,
        snippet="<h1>Same-day dental implants in Austin — from £1,900, with a 5-year guarantee</h1>",
    ))

    # -------------------------------------------------------------------- CTA
    cta_count = 0
    cta_examples = []
    for el in soup.find_all(["a", "button", "input"]):
        label = ""
        if el.name == "input":
            label = el.get("value") or ""
        else:
            label = text_of(el)
        l = label.lower().strip()
        if l and any(w in l for w in CTA_WORDS) and len(l) <= 60:
            cta_count += 1
            if len(cta_examples) < 3:
                cta_examples.append(label.strip())
    if cta_count >= 3:
        st, ev = "pass", f"{cta_count} clear calls to action, e.g. " + "; ".join(f"“{short(x, 30)}”" for x in cta_examples) + "."
    elif cta_count >= 1:
        st, ev = "warn", f"Only {cta_count} call to action found."
    else:
        st, ev = "fail", "No clear call to action detected on the homepage."
    checks.append(C(
        "content.cta", "content", "Every screen has an obvious next step", st, 2.0, ev,
        "Traffic without a next step is wasted; the primary CTA should be visible without scrolling.",
        "Add one primary CTA repeated down the page (book/call/get a quote) and one secondary (see pricing).",
        impact=5, effort=2,
    ))

    # ---------------------------------------------------------------- contact
    phones = [x for p in pages for x in p.phones]
    emails = [x for p in pages for x in p.emails]
    contact_page = any(re.search(r"contact|about|kontakt|контакт", p.url, re.I) for p in pages)
    if (phones or emails) and contact_page:
        st, ev = "pass", f"Contact details visible; contact page found."
    elif phones or emails:
        st, ev = "warn", "Contact details exist but no dedicated contact page was crawled."
    else:
        st, ev = "fail", "No phone number, email or contact page found."
    checks.append(C(
        "content.contact", "content", "Contact details are one click away", st, 1.4, ev,
        "Buyers who cannot verify a real business bounce; local buyers need a phone number.",
        "Show phone and email in the header/footer and create a contact page with a map and hours.",
        impact=4, effort=1,
    ))

    # ------------------------------------------------------------------ trust
    trust_hits = [w for w in TRUST_WORDS if w in low]
    trust_pages = [p for p in pages if re.search(r"case|portfolio|review|testimonial|about|work", p.url, re.I)]
    if len(trust_hits) >= 4 or (len(trust_hits) >= 2 and trust_pages):
        st, ev = "pass", f"Trust signals found ({', '.join(trust_hits[:6])})."
    elif trust_hits or trust_pages:
        st, ev = "warn", f"Limited trust signals: {', '.join(trust_hits[:4]) or 'no keywords'}; {len(trust_pages)} proof page(s)."
    else:
        st, ev = "warn", "No reviews, case studies, guarantees or client logos detected in the text (logos may be images)."
    checks.append(C(
        "content.trust", "content", "Proof reduces buying risk", st, 1.8, ev,
        "Specific proof (names, numbers, outcomes) is the cheapest conversion-rate improvement available.",
        "Add 3 named testimonials with photos, one case study with numbers, and a guarantee.",
        impact=5, effort=3,
    ))

    # ---------------------------------------------------------------- pricing
    has_pricing = any(re.search(r"pricing|prices|tarif|тариф|цен[ыа]|preise|precios", p.url, re.I) for p in pages)
    price_mentions = len(re.findall(r"(?:[$€£₽]\s?\d[\d,.]*|\d[\d,.]*\s?(?:USD|EUR|GBP|RUB|руб|€|£))", h.text))
    if has_pricing or price_mentions >= 2:
        st, ev = "pass", f"Pricing information present ({price_mentions} price mention(s))."
    else:
        st, ev = "warn", "No pricing page or prices detected."
    checks.append(C(
        "content.pricing", "content", "Pricing is transparent", st, 1.0, ev,
        "Hidden pricing is the most common reason B2B visitors leave; ranges filter unqualified leads.",
        "Publish starting prices or packages, or a “from £X” anchor with what changes the price.",
        impact=3, effort=2,
    ))

    # --------------------------------------------------------------------- FAQ
    faq_pages = [p for p in pages if p.has_faq_markers]
    if faq_pages:
        st, ev = "pass", f"FAQ content found on {len(faq_pages)} page(s)."
    else:
        st, ev = "fail", "No FAQ or question-based content found."
    checks.append(C(
        "content.faq", "content", "Objections are answered on the page", st, 1.2, ev,
        "Unanswered objections become lost sales and support tickets.",
        "Add 5–8 FAQs covering price, timeline, guarantees, process and “what if it doesn't work”.",
        impact=3, effort=2,
    ))

    # -------------------------------------------------------------------- blog
    content_pages = [p for p in pages if re.search(r"blog|news|article|insight|resource|guide|journal", p.url, re.I)]
    if content_pages:
        st, ev = "pass", f"{len(content_pages)} article/resource page(s) crawled."
    else:
        st, ev = "warn", "No blog, news or resource section found."
    checks.append(C(
        "content.blog", "content", "A content engine attracts demand", st, 0.8, ev,
        "Educational content wins long-tail search and gives AI engines something to cite.",
        "Publish one useful answer per week targeting a real customer question, then link it from service pages.",
        impact=3, effort=4,
    ))

    # ------------------------------------------------------------ readability
    rd = readability(h.text)
    if not rd.get("ok"):
        st, ev = "info", "Not enough English text to score readability (or the page is not in English)."
    elif 50 <= rd["score"] <= 75:
        st, ev = "pass", f"Flesch Reading Ease {rd['score']} — plain, professional English."
    elif 35 <= rd["score"] < 50:
        st, ev = "warn", f"Flesch Reading Ease {rd['score']} — fairly difficult."
    elif rd["score"] > 75:
        st, ev = "pass", f"Flesch Reading Ease {rd['score']} — very easy to read."
    else:
        st, ev = "fail", f"Flesch Reading Ease {rd['score']} — difficult jargon-heavy copy."
    checks.append(C(
        "content.readability", "content", "Copy is easy to scan and understand", st, 0.9, ev,
        "Short sentences and concrete words raise comprehension and conversion, and are easier for AI to quote.",
        "Target 15–20 words per sentence, use “you”, and replace jargon with the customer's words.",
        impact=3, effort=3,
    ))

    # ---------------------------------------------------------------- length
    wc = h.word_count
    if 450 <= wc <= 2200:
        st, ev = "pass", f"Homepage has {wc} words."
    elif 250 <= wc < 450:
        st, ev = "warn", f"Homepage has {wc} words — light on detail."
    elif wc > 2200:
        st, ev = "warn", f"Homepage has {wc} words — long; consider moving detail to subpages."
    else:
        st, ev = "fail", f"Homepage has only {wc} words."
    checks.append(C(
        "content.length", "content", "The homepage covers enough to qualify a lead", st, 0.8, ev,
        "Too little copy leaves questions unanswered; too much hides the CTA.",
        "Aim for 500–1,200 words: offer, proof, process, pricing anchor, FAQ and CTA.",
        impact=2, effort=3,
    ))

    # ---------------------------------------------------------------- about
    about = [p for p in pages if re.search(r"about|team|company|who-we-are|о-нас|команд", p.url, re.I)]
    if about:
        st, ev = "pass", f"About/team page found: {short(about[0].url, 80)}."
    else:
        st, ev = "warn", "No about/team page was found."
    checks.append(C(
        "content.about", "content", "The people behind the business are visible", st, 0.5, ev,
        "Named humans with faces raise trust and support E-E-A-T signals.",
        "Add an about page with founder names, photos, credentials and the story.",
        impact=2, effort=2,
    ))

    # ---------------------------------------------------------------- local
    address = bool(
        re.search(r"\b\d{1,5}\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Blvd|Boulevard)\b", h.text)
        or re.search(r"(?:ул\.|улица|проспект|пр-т|д\.)\s*\d+", h.text, re.I)
    )
    map_embed = any("google.com/maps" in (f.get("src") or "") or "yandex.ru/map" in (f.get("src") or "") for f in h.iframes)
    local_schema = any(t in {"LocalBusiness", "Dentist", "Restaurant", "Store", "ProfessionalService", "MedicalBusiness"} for p in pages for t in p.jsonld_types)
    if (address and map_embed) or local_schema:
        st, ev = "pass", "Local business signals found (address/map/schema)."
    elif address or map_embed:
        st, ev = "warn", "Some local signals found; add LocalBusiness schema and a map."
    else:
        st, ev = "info", "No local business signals (may be intentional for online-only businesses)."
    checks.append(C(
        "content.local", "content", "Local signals support “near me” discovery", st, 0.6, ev,
        "Local intent drives high-converting calls and visits; consistency between site and map listings matters.",
        "Add a full NAP block, an embedded map and LocalBusiness schema matching the Google Business Profile.",
        impact=3, effort=2,
    ))

    # -------------------------------------------------------------- numbers
    nums = len(re.findall(r"\b\d{1,3}(?:[.,]\d+)?\s?(?:%|percent|k|m|bn|million|billion|x|years?|days?|hours?)\b", h.text, re.I))
    if nums >= 5:
        st, ev = "pass", f"{nums} quantified claims on the homepage."
    elif nums >= 1:
        st, ev = "warn", f"Only {nums} quantified claim(s)."
    else:
        st, ev = "fail", "No numbers, timeframes or quantified outcomes on the homepage."
    checks.append(C(
        "content.specificity", "content", "Claims are quantified", st, 0.7, ev,
        "Specific numbers are credible, memorable and quotable by AI assistants.",
        "Replace adjectives with numbers: response time, project duration, results, prices, years.",
        impact=3, effort=2,
    ))

    return checks
