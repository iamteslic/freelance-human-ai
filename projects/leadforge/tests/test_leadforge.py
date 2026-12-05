"""LeadForge tests (pure functions, no network)."""
from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "auditlift"))
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "mailhealth"))
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "accesscheck"))

from leadforge.engine import Prospect, digital_score, draft_text, grade_for, snapshot_html, _write_outputs  # noqa: E402


def sample() -> Prospect:
    return Prospect(name="Acme Dental", website="https://acme.example", domain="acme.example",
                    category="dentist", city="Leeds", phone="+00 000 000 0000", email="hi@acme.example",
                    website_score=54.0, ai_score=22.0, email_score=57.0, access_score=63.0,
                    digital_score=58.0, grade="E",
                    website_top=["No H1 to communicate the value proposition."],
                    email_top=["No DMARC record at _dmarc.acme.example"],
                    access_top=["No accessibility statement page was found."], statement="missing")


class TestLeadForge(unittest.TestCase):
    def test_digital_score(self):
        self.assertEqual(digital_score(80, 60, 40), 62.0)
        self.assertEqual(digital_score(80, None, None), 80.0)
        self.assertEqual(digital_score(None, None, None), 0.0)

    def test_grade(self):
        self.assertEqual(grade_for(95), "A")
        self.assertEqual(grade_for(58), "E")

    def test_snapshot(self):
        html = snapshot_html(sample())
        for needle in ("Acme Dental", "58", "Website / AI", "Email", "Accessibility", "No DMARC"):
            self.assertIn(needle, html)
        self.assertNotIn("None", html)

    def test_draft(self):
        text = draft_text(sample())
        self.assertIn("acme.example", text)
        self.assertIn("Digital Trust score is 58/100", text)
        self.assertIn("No DMARC", text)
        self.assertIn("stop", text)

    def test_outputs(self):
        tmp = tempfile.mkdtemp(prefix="leadforge-")
        p = sample()
        p.snapshot = os.path.join(tmp, "snapshots", "acme.html")
        p.draft = os.path.join(tmp, "drafts", "acme.txt")
        os.makedirs(os.path.dirname(p.snapshot), exist_ok=True)
        os.makedirs(os.path.dirname(p.draft), exist_ok=True)
        open(p.snapshot, "w").write(snapshot_html(p))
        open(p.draft, "w").write(draft_text(p))
        _write_outputs(tmp, [p])
        for name in ("prospects.csv", "prospects.json", "prospects.html"):
            self.assertTrue(os.path.exists(os.path.join(tmp, name)))
        self.assertIn("Acme Dental", open(os.path.join(tmp, "prospects.html")).read())


if __name__ == "__main__":
    unittest.main(verbosity=2)
