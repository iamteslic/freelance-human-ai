"""UptimeWatch tests (local fixture server, no external network)."""
from __future__ import annotations

import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from uptimewatch import db  # noqa: E402
from uptimewatch.checker import check  # noqa: E402
from uptimewatch.report import render  # noqa: E402


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path == "/fail":
            body = b"error"; self.send_response(500)
        else:
            body = b"ok page"; self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class TestChecker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        cls.port = cls.httpd.server_port
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown(); cls.httpd.server_close()

    def test_ok(self):
        r = check(f"http://127.0.0.1:{self.port}/ok")
        self.assertTrue(r.ok)
        self.assertEqual(r.status, 200)
        self.assertGreaterEqual(r.ms, 0)
        self.assertTrue(r.content_hash)

    def test_fail(self):
        r = check(f"http://127.0.0.1:{self.port}/fail")
        self.assertFalse(r.ok)
        self.assertEqual(r.status, 500)

    def test_change(self):
        r = check(f"http://127.0.0.1:{self.port}/ok")
        changed = check(f"http://127.0.0.1:{self.port}/ok", previous_hash="deadbeef")
        self.assertTrue(changed.changed)
        self.assertFalse(check(f"http://127.0.0.1:{self.port}/ok", previous_hash=r.content_hash).changed)


class TestDbAndReport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="uptimewatch-")
        self.path = os.path.join(self.tmp, "u.db")
        self.con = db.connect(self.path)

    def test_roundtrip(self):
        mid = db.add(self.con, "https://example.com", "Example", "ops@example.com")
        self.assertGreater(mid, 0)
        r = check("https://example.com")
        r.ok, r.status, r.ms = True, 200, 120
        db.record(self.con, mid, r)
        up = db.uptime(self.con, mid)
        self.assertEqual(up["total"], 1)
        self.assertEqual(up["pct"], 100.0)
        self.assertTrue(db.latest(self.con, mid)["ok"])
        html = render(self.path)
        self.assertIn("Example", html)
        self.assertIn("example.com", html)
        self.assertIn("100.0%", html)

    def test_empty_dashboard(self):
        html = render(self.path)
        self.assertIn("No monitors yet", html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
