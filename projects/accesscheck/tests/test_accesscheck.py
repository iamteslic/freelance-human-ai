"""AccessCheck tests with a local fixture site."""
from __future__ import annotations

import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "auditlift"))

from auditlift.config import AuditOptions  # noqa: E402
from accesscheck.engine import run, grade_for  # noqa: E402
from accesscheck.report import render_html, statement_html, fixpack  # noqa: E402
from accesscheck.service import audit_domain  # noqa: E402

HOME = """<!doctype html><html lang="en"><head><title>Acme Dental</title>
<meta name="viewport" content="width=device-width, initial-scale=1"></head><body>
<header><nav><a href="/">Home</a><a href="/accessibility">Accessibility</a></nav></header>
<main><h1>Dental care in Leeds</h1>
<img src="/team.jpg">
<form action="/contact" method="post"><input id="email" type="email"></form>
<p>Call us on <a href="tel:+000000000000">+00 000 000 0000</a>.</p></main>
<footer><a href="/accessibility">Accessibility statement</a></footer></body></html>"""

STATEMENT = """<!doctype html><html lang="en"><head><title>Accessibility statement</title></head>
<body><main><h1>Accessibility statement</h1>
<p>Acme Dental aims to conform to WCAG 2.2 Level AA. This statement was last reviewed on 1 November 2026.</p>
<p>Known limitations: the booking form is not fully accessible yet. Contact access@acme.example for help.</p>
<p>If you are not satisfied, contact the supervisory authority or the ombudsman.</p>
</main></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        p = self.path.split("?")[0]
        body = HOME if p == "/" else STATEMENT if p == "/accessibility" else "<html><body>Not found</body></html>"
        code = 200 if p in ("/", "/accessibility") else 404
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class TestAccess(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        cls.port = cls.httpd.server_port
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown(); cls.httpd.server_close()

    def test_review(self):
        opts = AuditOptions(max_pages=5, pdf=False, formats="json", charts=False, fixpack=False,
                            delay=0.0, timeout=8, audit_security=False)
        report = run(f"http://127.0.0.1:{self.port}/", opts)
        self.assertEqual(report.domain, f"127.0.0.1:{self.port}")
        self.assertTrue(report.statement.found)
        self.assertIn("WCAG 2.2 AA", report.statement.conformance)
        self.assertTrue(report.statement.gaps)
        self.assertTrue(report.statement.enforcement)
        ids = {f.id: f for f in report.findings}
        self.assertIn(ids["a11y.alt"].status, ("fail", "warn"))
        self.assertIn(ids["a11y.labels"].status, ("fail", "warn"))
        self.assertEqual(ids["eaa.feedback"].status, "pass")
        self.assertGreater(report.overall, 0)

    def test_statement_and_report(self):
        opts = AuditOptions(max_pages=5, pdf=False, formats="json", charts=False, fixpack=False,
                            delay=0.0, timeout=8, audit_security=False)
        report = run(f"http://127.0.0.1:{self.port}/", opts)
        st = statement_html(report)
        self.assertIn("[Company name]", st)
        self.assertIn("WCAG 2.2", st)
        self.assertIn("Known limitations", st)
        html = render_html(report)
        self.assertIn("EAA", html)
        self.assertIn("Accessibility statement", html)
        pack = fixpack(report)
        self.assertIn("accessibility-statement.html", pack)
        self.assertIn("wcag-roadmap.csv", pack)

    def test_grade(self):
        self.assertEqual(grade_for(95), "A")
        self.assertEqual(grade_for(50), "E")


if __name__ == "__main__":
    unittest.main(verbosity=2)
