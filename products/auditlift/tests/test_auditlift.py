"""AuditLift test suite (stdlib unittest, no network required)."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from auditlift.analyze import C, pct, share, short  # noqa: E402
from auditlift.config import AuditOptions, Brand  # noqa: E402
from auditlift.crawl import SiteData  # noqa: E402
from auditlift.engine import audit, slug, to_json  # noqa: E402
from auditlift.extract import extract_page  # noqa: E402
from auditlift.fixes import build_fixpack  # noqa: E402
from auditlift.models import Fetched, grade_for  # noqa: E402
from auditlift.net import parse_ai_rules, registrable_domain, star_blocks_all  # noqa: E402
from auditlift.report import html as htmlmod  # noqa: E402
from auditlift.report import pdf as pdfmod  # noqa: E402
from auditlift.score import analyse  # noqa: E402

HOME = """<!doctype html>
<html lang="en"><head>
<title>Emergency plumber in Leeds | FastPipe</title>
<meta name="description" content="24/7 emergency plumbing in Leeds. Fixed call-out fee, 60-minute response, 12-month guarantee. Call now.">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="http://127.0.0.1:{port}/">
<meta property="og:title" content="Emergency plumber in Leeds">
<meta property="og:description" content="24/7 emergency plumbing in Leeds.">
<meta property="og:image" content="http://127.0.0.1:{port}/og.png">
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"Plumber","name":"FastPipe","url":"http://127.0.0.1:{port}/","logo":"http://127.0.0.1:{port}/logo.png","sameAs":["https://example.com/fastpipe"],"telephone":"+44 113 000 0000"}}
</script>
</head><body>
<header><nav><a href="/">Home</a><a href="/pricing">Pricing</a><a href="/about">About</a><a href="/contact">Contact</a></nav></header>
<main>
<h1>Emergency plumber in Leeds — 60-minute response</h1>
<p>In short: FastPipe fixes leaks, boilers and blocked drains across Leeds, 24/7. Fixed call-out from £79 with a 12-month guarantee.</p>
<h2>What we fix</h2>
<ul><li>Leaks</li><li>Boilers</li><li>Blocked drains</li></ul>
<h2>Frequently asked questions</h2>
<h3>How fast can you arrive?</h3><p>Within 60 minutes for emergencies in Leeds, 7 days a week.</p>
<h3>How much does it cost?</h3><p>Call-out starts at £79 and we confirm the price before starting work.</p>
<img src="/photo.jpg" alt="Plumber fixing a boiler" width="800" height="600">
<form action="/contact" method="post"><label for="email">Email</label><input id="email" type="email" name="email" autocomplete="email"><button>Send</button></form>
<p>Call <a href="tel:+441130000000">+44 113 000 0000</a> or email <a href="mailto:help@fastpipe.example">help@fastpipe.example</a>.</p>
<div>Testimonials: 4.9/5 from 213 reviews. 18 years of experience. Guarantee included.</div>
</main>
<footer><a href="/privacy">Privacy Policy</a> <a href="/terms">Terms</a> <a href="/cookies">Cookie Policy</a></footer>
</body></html>"""

ABOUT = """<!doctype html><html lang="en"><head><title>About FastPipe | Leeds plumbers</title>
<meta name="description" content="FastPipe has served Leeds since 2008 with emergency plumbing and boiler repair."></head>
<body><main><h1>About FastPipe</h1><p>Founded in 2008, FastPipe employs 14 engineers across Leeds.</p>
<p>Written by Alex Smith. Published 2026-01-10. Updated 2026-11-02.</p></main></body></html>"""

PRICING = """<!doctype html><html lang="en"><head><title>Pricing | FastPipe Leeds</title>
<meta name="description" content="Transparent plumbing prices in Leeds: call-out £79, boiler repair from £120."></head>
<body><main><h1>Pricing</h1><p>Call-out £79. Boiler repair from £120. Emergency drain clearance £140.</p>
<h2>Do you charge for a quote?</h2><p>No. Quotes are free and confirmed before work starts.</p></main></body></html>"""

CONTACT = """<!doctype html><html lang="en"><head><title>Contact FastPipe | Leeds</title>
<meta name="description" content="Call FastPipe 24/7 on +44 113 000 0000 or email help@fastpipe.example."></head>
<body><main><h1>Contact us</h1><p>Phone +44 113 000 0000. Email help@fastpipe.example. 12 Kirkstall Road, Leeds.</p></main></body></html>"""

ROBOTS = """User-agent: *
Allow: /
Disallow: /admin/

User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

Sitemap: http://127.0.0.1:{port}/sitemap.xml
"""

SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>http://127.0.0.1:{port}/</loc></url>
<url><loc>http://127.0.0.1:{port}/pricing</loc></url>
<url><loc>http://127.0.0.1:{port}/about</loc></url>
<url><loc>http://127.0.0.1:{port}/contact</loc></url>
</urlset>"""

LLMS = """# FastPipe

> Emergency plumbing in Leeds with a 60-minute response and a 12-month guarantee.

## Key pages
- [Pricing](http://127.0.0.1:{port}/pricing): call-out fees and repair prices
- [Contact](http://127.0.0.1:{port}/contact): phone and email
"""

CSS = "body{font-family:sans-serif;color:#111}"


class FixtureHandler(BaseHTTPRequestHandler):
    port = 0

    def log_message(self, *args):
        pass

    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        p = self.path.split("?")[0]
        port = self.server.server_port
        if p == "/":
            return self._send(200, HOME.format(port=port))
        if p == "/about":
            return self._send(200, ABOUT)
        if p == "/pricing":
            return self._send(200, PRICING)
        if p == "/contact":
            return self._send(200, CONTACT)
        if p == "/robots.txt":
            return self._send(200, ROBOTS.format(port=port), "text/plain")
        if p == "/sitemap.xml":
            return self._send(200, SITEMAP.format(port=port), "application/xml")
        if p == "/llms.txt":
            return self._send(200, LLMS.format(port=port), "text/plain")
        if p == "/.well-known/security.txt":
            return self._send(200, "Contact: mailto:security@fastpipe.example\n", "text/plain")
        if p == "/style.css":
            return self._send(200, CSS, "text/css", {"Cache-Control": "public, max-age=31536000"})
        if p == "/style2.css":
            return self._send(200, CSS, "text/css", {"Cache-Control": "public, max-age=31536000"})
        if p in ("/photo.jpg", "/og.png", "/logo.png"):
            return self._send(404, "no", "text/plain")
        return self._send(404, "<html><body><h1>Not found</h1></body></html>")

    def do_HEAD(self):
        self.do_GET()


class TestParsing(unittest.TestCase):
    def test_registrable_domain(self):
        self.assertEqual(registrable_domain("www.example.co.uk"), "example.co.uk")
        self.assertEqual(registrable_domain("shop.example.com"), "example.com")
        self.assertEqual(registrable_domain("localhost"), "localhost")

    def test_star_block(self):
        self.assertTrue(star_blocks_all("User-agent: *\nDisallow: /\n"))
        self.assertFalse(star_blocks_all("User-agent: GPTBot\nDisallow: /\n\nUser-agent: *\nDisallow: /admin\n"))

    def test_ai_rules(self):
        rules = parse_ai_rules("User-agent: *\nAllow: /\n\nUser-agent: GPTBot\nDisallow: /\n")
        self.assertEqual(rules["GPTBot"], "blocked")
        self.assertEqual(rules["ClaudeBot"], "allowed")

    def test_grade(self):
        self.assertEqual(grade_for(95), "A")
        self.assertEqual(grade_for(72), "C")
        self.assertEqual(grade_for(20), "F")

    def test_helpers(self):
        self.assertEqual(pct(1, 4), 25.0)
        self.assertEqual(share([True, False]), 50.0)
        self.assertTrue(short("x" * 30, 10).endswith("…"))


class TestExtraction(unittest.TestCase):
    def test_extract_home(self):
        f = Fetched(
            url="http://example.com/",
            final_url="http://example.com/",
            status=200,
            headers={"content-type": "text/html"},
            text=HOME.format(port=80),
            body=HOME.format(port=80).encode(),
            size=len(HOME.format(port=80)),
        )
        page = extract_page(f)
        self.assertIn("Emergency plumber", page.h1[0])
        self.assertEqual(len(page.h1), 1)
        self.assertTrue(page.meta_description.startswith("24/7"))
        self.assertIn("Plumber", page.jsonld_types)
        self.assertTrue(page.has_main)
        self.assertTrue(page.has_faq_markers)
        self.assertGreaterEqual(page.internal_link_count, 3)
        self.assertIn("help@fastpipe.example", page.emails)


class TestFixpack(unittest.TestCase):
    def test_fixpack_files(self):
        f = Fetched(
            url="http://example.com/",
            final_url="http://example.com/",
            status=200,
            headers={"content-type": "text/html"},
            text=HOME.format(port=80),
            body=HOME.format(port=80).encode(),
            size=100,
        )
        page = extract_page(f)
        site = SiteData(
            target="http://example.com", final_url="http://example.com/",
            started_at="2026-01-01T00:00:00Z", duration_s=1.0, pages=[page],
            robots=ROBOTS.format(port=80), sitemap_urls=[], request_count=1,
        )
        result = analyse(site, AuditOptions())
        pack = build_fixpack(result, Brand())
        self.assertIn("robots.txt", pack)
        self.assertIn("llms.txt", pack)
        self.assertIn("schema-organization.json", pack)
        self.assertIn("FastPipe", pack["llms.txt"])
        json.loads(pack["schema-organization.json"])


class TestEndToEnd(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
        cls.port = cls.httpd.server_port
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.tmp = tempfile.mkdtemp(prefix="auditlift-test-")

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_audit_and_reports(self):
        opts = AuditOptions(
            max_pages=5, pdf=False, formats="html,json",
            output_dir=self.tmp, delay=0.0, timeout=8, connect_timeout=3,
            max_links_to_check=8,
        )
        result, paths = audit(f"http://127.0.0.1:{self.port}/", opts, Brand())
        self.assertGreaterEqual(result.page_count, 3)
        self.assertGreater(result.overall, 40)
        self.assertTrue(os.path.exists(paths["html"]))
        self.assertTrue(os.path.exists(paths["json"]))
        data = json.load(open(paths["json"], encoding="utf-8"))
        self.assertEqual(data["target"], f"http://127.0.0.1:{self.port}/")
        self.assertIn("categories", data)
        self.assertTrue(any(c["id"] == "ai.llms_txt" and c["status"] == "pass" for c in data["checks"]))
        self.assertTrue(any(c["id"] == "seo.title" and c["status"] == "pass" for c in data["checks"]))
        self.assertIn("download", open(paths["html"], encoding="utf-8").read().lower())

    def test_pdf_engine(self):
        doc = pdfmod.Doc(Brand(), title="Test report", header_footer=False)
        doc.h1("Hello PDF")
        doc.p("This is a test of the PDF pipeline.")
        out = os.path.join(self.tmp, "test.pdf")
        path = pdfmod.write_pdf(doc, out)
        if path is None:
            self.skipTest("LibreOffice not available")
        self.assertTrue(os.path.exists(path))
        self.assertGreater(os.path.getsize(path), 5000)


if __name__ == "__main__":
    unittest.main(verbosity=2)


class TestBadgeAndUi(unittest.TestCase):
    def test_badge_files(self):
        from auditlift.badge import make_badge

        tmp = tempfile.mkdtemp(prefix="auditlift-badge-")
        paths = make_badge(78.0, "Test Studio", tmp, url="https://example.com")
        self.assertTrue(os.path.exists(paths["svg"]))
        self.assertTrue(os.path.exists(paths["png"]))
        svg = open(paths["svg"], encoding="utf-8").read()
        self.assertIn("78", svg)
        self.assertIn("Test Studio", svg)

    def test_landing_html(self):
        from auditlift.webui import landing_html

        page = landing_html(Brand(), [
            {"domain": "example.com", "score": 54, "grade": "E", "date": "2026-12-05",
             "href": "/files/samples/x/report.html"}
        ])
        for needle in ("Run free audit", "AI", "Sample reports", "$99", "Agency"):
            self.assertIn(needle, page)
        self.assertIn("/files/samples/x/report.html", page)

    def test_public_url_guard(self):
        from auditlift.net import host_is_public
        from auditlift.webui import _is_public_url

        self.assertFalse(_is_public_url("http://127.0.0.1:8080/"))
        self.assertFalse(_is_public_url("http://169.254.169.254/latest/meta-data"))
        self.assertFalse(_is_public_url("file:///etc/passwd"))
        self.assertFalse(host_is_public("http://10.0.0.1/"))

    def test_deny_private_fetch(self):
        from auditlift.net import Fetcher

        f = Fetcher("test", deny_private=True)
        out = f.get("http://127.0.0.1:9/", allow_robots=True)
        self.assertIn("blocked", out.error)

    def test_quick_html(self):
        from auditlift.quick import render_html
        from auditlift.models import AuditResult, CategoryScore, Check

        r = AuditResult(target="https://example.com", final_url="https://example.com",
                        started_at="2026-01-01T00:00:00Z", duration_s=1.0, page_count=1)
        r.checks = [
            Check("seo.h1", "seo", "One clear H1", "fail", evidence="No H1", fix="Add one"),
            Check("ai.llms_txt", "ai", "llms.txt", "warn", evidence="Missing", fix="Publish it"),
        ]
        r.categories = [CategoryScore("seo", "Search foundations", 0.2, 50, 62, r.checks[:1])]
        r.overall, r.grade = 50.0, "E"
        page = render_html(r, Brand(), "")
        self.assertIn("Quick website audit", page)
        self.assertIn("One clear H1", page)


class TestFailureModes(unittest.TestCase):
    def test_unreachable_site_is_not_scored(self):
        tmp = tempfile.mkdtemp(prefix="auditlift-unreachable-")
        opts = AuditOptions(max_pages=1, pdf=False, formats="json", output_dir=tmp,
                            delay=0.0, timeout=3, connect_timeout=2)
        result, paths = audit("http://127.0.0.1:1/", opts, Brand())
        self.assertEqual(result.overall, 0.0)
        self.assertEqual(result.grade, "F")
        self.assertEqual(result.categories, [])
        self.assertEqual(result.checks[0].id, "audit.reachable")
        self.assertTrue((result.meta or {}).get("unreachable"))
        self.assertTrue(os.path.exists(paths["json"]))

    def test_fixpack_sitemap(self):
        from auditlift.models import Page
        from auditlift.crawl import SiteData

        page = Page(url="https://example.com/", final_url="https://example.com/", status=200,
                    title="Example", h1=["Example"], text="word " * 400, word_count=400)
        site = SiteData(target="https://example.com", final_url="https://example.com/", pages=[page])
        result = analyse(site, AuditOptions())
        pack = build_fixpack(result, Brand())
        self.assertIn("sitemap.xml", pack)
        self.assertIn("<urlset", pack["sitemap.xml"])
        self.assertIn("https://example.com/", pack["sitemap.xml"])


class TestMonitoring(unittest.TestCase):
    def test_history_roundtrip_and_diff(self):
        from auditlift.engine import previous_audit, record_history
        from auditlift.models import AuditResult, CategoryScore, Check

        tmp = tempfile.mkdtemp(prefix="auditlift-monitor-")
        old = AuditResult(target="https://example.com", final_url="https://example.com",
                          started_at="2026-01-01T00:00:00Z", duration_s=1.0, page_count=1)
        old.checks = [Check("seo.h1", "seo", "One clear H1", "fail", evidence="No H1", fix="Add one")]
        old.categories = [CategoryScore("seo", "Search foundations", 1.0, 40, 62, old.checks)]
        old.overall, old.grade = 40.0, "E"
        record_history(tmp, old)
        prev = previous_audit(tmp, "https://example.com")
        self.assertIsNotNone(prev)
        self.assertEqual(prev["checks"]["seo.h1"], "fail")

        new = AuditResult(target="https://example.com", final_url="https://example.com",
                          started_at="2026-02-01T00:00:00Z", duration_s=1.0, page_count=1)
        new.checks = [Check("seo.h1", "seo", "One clear H1", "pass", evidence="One H1", fix="—")]
        new.categories = [CategoryScore("seo", "Search foundations", 1.0, 100, 62, new.checks)]
        new.overall, new.grade = 100.0, "A"
        section = __import__("auditlift.report.html", fromlist=["render"]).render(
            new, Brand(), AuditOptions(pdf=False), {}, {}, [("01 Feb", 100.0)], prev
        )
        self.assertIn("What changed", section)
        self.assertIn("One clear H1", section)
        self.assertIn("Fixed", section)

    def test_read_clients(self):
        from auditlift.monitor import _read_clients

        tmp = tempfile.mkdtemp(prefix="auditlift-clients-")
        path = os.path.join(tmp, "clients.csv")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("url,company,email\nhttps://example.com,Example,hi@example.com\n")
        rows = _read_clients(path)
        self.assertEqual(rows[0]["url"], "https://example.com")
        self.assertEqual(rows[0]["company"], "Example")
