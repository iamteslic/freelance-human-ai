"""Static accessibility checks (no rendering required)."""
from __future__ import annotations

import re
from typing import List

from ..extract import soup_of, text_of
from ..models import Check
from . import C, home, html_pages, pct, short

GENERIC_LINK_TEXT = {
    "click here", "here", "read more", "learn more", "more", "this link", "link",
    "подробнее", "читать далее", "здесь", "узнать больше", "нажмите здесь",
    "mehr", "hier", "en savoir plus", "cliquez ici", "más información", "leer más",
}


def run(site, opts) -> List[Check]:
    h = home(site)
    checks: List[Check] = []
    if not h:
        return checks
    soup = soup_of(h.html)

    # --------------------------------------------------------------- labels
    unlabeled = 0
    total_fields = 0
    for inp in soup.find_all(["input", "select", "textarea"]):
        itype = (inp.get("type") or "text").lower()
        if itype in ("hidden", "submit", "button", "reset", "image"):
            continue
        total_fields += 1
        has = bool(inp.get("aria-label") or inp.get("aria-labelledby") or inp.get("title"))
        if not has and inp.get("id"):
            has = bool(soup.find("label", attrs={"for": inp.get("id")}))
        if not has and inp.find_parent("label"):
            has = True
        if not has:
            unlabeled += 1
    if total_fields == 0:
        st, ev = "info", "No form fields on the homepage."
    elif unlabeled == 0:
        st, ev = "pass", f"All {total_fields} form field(s) have an accessible label."
    elif unlabeled <= 1:
        st, ev = "warn", f"{unlabeled} of {total_fields} form field(s) lack a label."
    else:
        st, ev = "fail", f"{unlabeled} of {total_fields} form field(s) lack a label."
    checks.append(C(
        "a11y.labels", "a11y", "Every form field has a label", st, 2.4, ev,
        "Unlabelled fields are unusable with a screen reader and hurt form completion for everyone.",
        "Associate each field with a visible <label for>, or add aria-label when a visual label is impossible.",
        impact=4, effort=2,
        snippet='<label for="email">Work email</label>\n<input id="email" name="email" type="email" autocomplete="email">',
    ))

    # ------------------------------------------------------------ link text
    links = [a for a in soup.find_all("a", href=True)]
    generic = 0
    for a in links:
        t = text_of(a).strip().lower()
        if t in GENERIC_LINK_TEXT or (t and len(t) <= 3 and t in {"→", ">", "»", "..."}):
            generic += 1
    if not links:
        st, ev = "info", "No links on the homepage."
    else:
        p = pct(generic, len(links))
        if p <= 5:
            st, ev = "pass", f"{generic} of {len(links)} links use generic text."
        elif p <= 15:
            st, ev = "warn", f"{generic} of {len(links)} links ({p}%) use generic text like “click here”."
        else:
            st, ev = "fail", f"{p}% of links use generic text, which is meaningless out of context."
    checks.append(C(
        "a11y.link_text", "a11y", "Link text describes its destination", st, 1.2, ev,
        "Screen-reader users navigate by link list; “read more” x12 is unusable.",
        "Write descriptive links (“View dental pricing”) or add aria-label with the destination.",
        impact=3, effort=2,
    ))

    # ------------------------------------------------------------ heading order
    seq = []
    for tag in soup.find_all(re.compile(r"^h[1-6]$")):
        try:
            seq.append(int(tag.name[1]))
        except Exception:
            pass
    jumps = 0
    prev = None
    for lvl in seq:
        if prev is not None and lvl > prev + 1:
            jumps += 1
        prev = lvl
    if not seq:
        st, ev = "warn", "No headings found on the homepage (covered in detail under SEO)."
    elif jumps == 0:
        st, ev = "pass", f"Heading levels are sequential ({len(seq)} headings)."
    elif jumps <= 2:
        st, ev = "warn", f"{jumps} heading level jump(s) detected."
    else:
        st, ev = "fail", f"{jumps} heading level jumps (e.g. H2 → H4) break the document outline."
    checks.append(C(
        "a11y.headings", "a11y", "Headings form a logical outline", st, 1.0, ev,
        "Assistive tech uses heading levels to build a page outline; skipped levels disorient users.",
        "Do not choose heading levels for visual size; use CSS for styling and keep levels sequential.",
        impact=2, effort=2,
    ))

    # --------------------------------------------------------------- iframes
    if h.iframes:
        missing = sum(1 for f in h.iframes if not (f.get("title") or "").strip())
        if missing == 0:
            st, ev = "pass", f"All {len(h.iframes)} iframe(s) have a title."
        else:
            st, ev = "warn", f"{missing} of {len(h.iframes)} iframe(s) have no title."
    else:
        st, ev = "info", "No iframes on the homepage."
    checks.append(C(
        "a11y.iframes", "a11y", "Embedded frames are labelled", st, 0.5, ev,
        "Screen readers announce an unlabelled iframe only as “frame”, with no clue about its content.",
        "Add a descriptive title attribute to every iframe.",
        impact=2, effort=1,
        snippet='<iframe src="…" title="Product demo video"></iframe>',
    ))

    # ---------------------------------------------------------- viewport zoom
    vp = (h.viewport or "").lower()
    if "user-scalable=no" in vp or re.search(r"maximum-scale\s*=\s*1(?:\.0)?\b", vp):
        st, ev = "fail", f"Zoom is disabled in the viewport: “{short(vp, 70)}”."
    elif vp:
        st, ev = "pass", "Pinch-zoom is allowed."
    else:
        st, ev = "warn", "No viewport meta tag, so mobile zoom behaviour is undefined."
    checks.append(C(
        "a11y.zoom", "a11y", "Users can zoom the page", st, 0.8, ev,
        "Disabling zoom is a WCAG failure and blocks low-vision users from reading the page.",
        "Remove user-scalable=no and maximum-scale=1 from the viewport tag.",
        impact=3, effort=1,
    ))

    # -------------------------------------------------------------- skip link
    has_skip = bool(
        soup.find("a", href=re.compile(r"^#(main|content|main-content|skip)", re.I))
        or soup.find("main")
    )
    skip_text = bool(re.search(r"skip to (main )?content|перейти к (основному )?содержимому", h.html, re.I))
    if skip_text:
        st, ev = "pass", "A skip-to-content link is present."
    elif has_skip:
        st, ev = "pass", "A main landmark is present (no explicit skip link)."
    else:
        st, ev = "warn", "No skip link and no <main> landmark."
    checks.append(C(
        "a11y.skip", "a11y", "Keyboard users can skip navigation", st, 0.5, ev,
        "Without a skip link, keyboard users must tab through the entire menu on every page.",
        'Add a visible-on-focus "Skip to content" link and wrap the content in <main id="main">.',
        impact=2, effort=1,
        snippet='<a class="skip" href="#main">Skip to content</a>',
    ))

    # ---------------------------------------------------------------- tables
    tables = soup.find_all("table")
    if tables:
        missing = sum(1 for t in tables if not t.find("th"))
        if missing == 0:
            st, ev = "pass", f"All {len(tables)} table(s) use header cells."
        else:
            st, ev = "warn", f"{missing} of {len(tables)} table(s) have no <th> header cells."
    else:
        st, ev = "info", "No tables on the homepage."
    checks.append(C(
        "a11y.tables", "a11y", "Data tables have headers", st, 0.4, ev,
        "Header cells let screen readers associate values with column names.",
        "Use <th scope=\"col\"> for column headers and a <caption> for the table.",
        impact=1, effort=2,
    ))

    # ------------------------------------------------------- aria-hidden focus
    bad_aria = 0
    for el in soup.find_all(attrs={"aria-hidden": "true"}):
        if el.find(["a", "button", "input", "select", "textarea"]) or el.name in ("a", "button", "input"):
            bad_aria += 1
    if bad_aria == 0:
        st, ev = "pass", "No focusable elements inside aria-hidden containers."
    else:
        st, ev = "fail", f"{bad_aria} aria-hidden container(s) still contain focusable elements."
    checks.append(C(
        "a11y.aria_hidden", "a11y", "Hidden elements are not focusable", st, 0.6, ev,
        "Keyboard focus can land on invisible controls, trapping users in a “ghost” interface.",
        "Remove aria-hidden from interactive containers or add tabindex=-1 and disable the controls.",
        impact=2, effort=2,
    ))

    # ------------------------------------------------------------ tabindex
    positive = [el for el in soup.find_all(attrs={"tabindex": True}) if str(el.get("tabindex", "")).lstrip("-").isdigit() and int(el.get("tabindex")) > 0]
    if not positive:
        st, ev = "pass", "No positive tabindex values."
    else:
        st, ev = "warn", f"{len(positive)} element(s) use a positive tabindex, which breaks natural focus order."
    checks.append(C(
        "a11y.tabindex", "a11y", "Focus order follows the DOM", st, 0.4, ev,
        "Positive tabindex values create a second, invisible tab order that rarely matches the visual one.",
        "Use tabindex=0 for custom controls and rely on DOM order for sequencing.",
        impact=2, effort=2,
    ))

    # ------------------------------------------------------------ autocomplete
    pw = [i for i in soup.find_all("input") if (i.get("type") or "").lower() in ("password", "email")]
    if pw:
        ok = sum(1 for i in pw if i.get("autocomplete"))
        if ok == len(pw):
            st, ev = "pass", "Email/password fields declare autocomplete."
        else:
            st, ev = "warn", f"{len(pw)-ok} of {len(pw)} email/password field(s) omit autocomplete."
    else:
        st, ev = "info", "No email/password fields on the homepage."
    checks.append(C(
        "a11y.autocomplete", "a11y", "Credential fields use autocomplete", st, 0.3, ev,
        "Autocomplete reduces typing errors and is required for WCAG 1.3.5 on common fields.",
        'Add autocomplete="email" and autocomplete="current-password" (or new-password).',
        impact=1, effort=1,
    ))

    # ------------------------------------------------------------ landmarks
    landmarks = sum([h.has_main, h.has_nav_tag, h.has_header_tag, h.has_footer_tag])
    if landmarks >= 3:
        st, ev = "pass", f"{landmarks} of 4 semantic landmarks present (main/nav/header/footer)."
    elif landmarks >= 1:
        st, ev = "warn", f"Only {landmarks} of 4 semantic landmarks present."
    else:
        st, ev = "fail", "No semantic landmarks (main/nav/header/footer) found."
    checks.append(C(
        "a11y.landmarks", "a11y", "Semantic landmarks help navigation", st, 0.8, ev,
        "Landmarks let screen-reader users jump directly between navigation regions.",
        "Wrap the page in <header>, <nav>, <main> and <footer>.",
        impact=2, effort=2,
    ))

    return checks
