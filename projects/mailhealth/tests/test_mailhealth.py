"""MailHealth test suite (no network)."""
from __future__ import annotations

import base64
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from mailhealth.checks import grade_for, run  # noqa: E402
from mailhealth.dkim import assess  # noqa: E402
from mailhealth.dmarc import parse as parse_dmarc  # noqa: E402
from mailhealth.dns import DNSData, valid_domain  # noqa: E402
from mailhealth.report import fixpack, render_html  # noqa: E402
from mailhealth.spf import parse as parse_spf  # noqa: E402

KEY_2048 = base64.b64encode(b"x" * 256).decode()
KEY_512 = base64.b64encode(b"x" * 64).decode()


def good_dns() -> DNSData:
    return DNSData(
        domain="example.com",
        mx=[(10, "mail.example.com")],
        a=["203.0.113.10"],
        spf=["v=spf1 include:_spf.google.com -all"],
        dmarc=["v=DMARC1; p=reject; sp=reject; rua=mailto:dmarc@example.com; adkim=s; aspf=s"],
        dkim={"selector1": [f"v=DKIM1; k=rsa; p={KEY_2048}"]},
        ds=["12345 8 2 ABCDEF"],
        mta_sts=["v=STSv1; id=20260101"],
        tls_rpt=["v=TLSRPTv1; rua=mailto:tlsrpt@example.com"],
        whois_created="2010-01-01T00:00:00Z",
    )


def bad_dns() -> DNSData:
    return DNSData(domain="bad.example", mx=[], spf=[], dmarc=[], dkim={})


class TestParsers(unittest.TestCase):
    def test_spf_good(self):
        info = parse_spf(["v=spf1 include:_spf.google.com -all"])
        self.assertTrue(info.valid)
        self.assertEqual(info.all_qualifier, "-")
        self.assertEqual(info.lookups, 1)
        self.assertFalse(info.errors)

    def test_spf_plus_all_and_multiple(self):
        info = parse_spf(["v=spf1 +all"])
        self.assertEqual(info.all_qualifier, "+")
        self.assertTrue(info.errors)
        multi = parse_spf(["v=spf1 -all", "v=spf1 include:x.com ~all"])
        self.assertTrue(multi.multiple)
        self.assertTrue(multi.errors)

    def test_spf_lookup_limit(self):
        record = "v=spf1 " + " ".join(f"include:s{i}.example.com" for i in range(12)) + " ~all"
        info = parse_spf([record])
        self.assertGreater(info.lookups, 10)
        self.assertTrue(any("10" in e for e in info.errors))

    def test_dmarc(self):
        info = parse_dmarc(["v=DMARC1; p=reject; pct=50; rua=mailto:a@example.com"])
        self.assertEqual(info.policy, "reject")
        self.assertEqual(info.pct, 50)
        self.assertTrue(info.rua)
        self.assertTrue(info.warnings)
        none = parse_dmarc(["v=DMARC1; p=none"])
        self.assertEqual(none.policy, "none")
        self.assertTrue(none.warnings)

    def test_dkim(self):
        good = assess({"selector1": [f"v=DKIM1; k=rsa; p={KEY_2048}"]})
        self.assertEqual(good.valid, ["selector1"])
        weak = assess({"s": [f"v=DKIM1; k=rsa; p={KEY_512}"]})
        self.assertEqual(weak.weak, ["s"])
        revoked = assess({"s": ["v=DKIM1; p="]})
        self.assertEqual(revoked.valid, [])
        self.assertEqual(revoked.revoked, ["s"])

    def test_grade(self):
        self.assertEqual(grade_for(95), "A")
        self.assertEqual(grade_for(55), "E")

    def test_valid_domain(self):
        self.assertTrue(valid_domain("example.com"))
        self.assertTrue(valid_domain("mail.example.co.uk"))
        self.assertFalse(valid_domain("localhost"))
        self.assertFalse(valid_domain("http://example.com"))


class TestChecks(unittest.TestCase):
    def test_good_domain_scores_well(self):
        report = run("example.com", good_dns())
        self.assertGreaterEqual(report.overall, 80)
        self.assertEqual(report.checks[0].id, "spf.present")
        self.assertTrue(any(c.id == "dmarc.policy" and c.status == "pass" for c in report.checks))

    def test_bad_domain_scores_low(self):
        report = run("bad.example", bad_dns())
        self.assertLess(report.overall, 45)
        self.assertTrue(any(c.id == "dmarc.present" and c.status == "fail" for c in report.checks))
        self.assertTrue(any(c.id == "spf.present" and c.status == "fail" for c in report.checks))

    def test_no_mail_domain(self):
        data = DNSData(domain="nomail.example", mx=[(0, "")], spf=["v=spf1 -all"],
                       dmarc=["v=DMARC1; p=reject; rua=mailto:d@nomail.example"])
        report = run("nomail.example", data)
        dkim = next(c for c in report.checks if c.id == "dkim.present")
        self.assertEqual(dkim.status, "info")

    def test_report_html_and_fixpack(self):
        report = run("example.com", good_dns())
        html = render_html(report)
        for needle in ("example.com", "SPF", "DMARC", "DNS fix pack", "Grade"):
            self.assertIn(needle, html)
        self.assertNotIn("**", html)
        pack = fixpack(report)
        self.assertIn("spf.txt", pack)
        self.assertIn("dmarc.txt", pack)
        self.assertIn("v=DMARC1", pack["dmarc.txt"])

    def test_txt_injection_is_escaped(self):
        data = good_dns()
        data.spf = ["v=spf1 -all"]
        data.txt["@"] = ["<script>alert(1)</script>"]
        report = run("example.com", data)
        html = render_html(report)
        self.assertNotIn("<script>alert(1)</script>", html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
