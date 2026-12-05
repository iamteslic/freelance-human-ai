"""MailHealth CLI."""
from __future__ import annotations

import argparse
import importlib
import os
import shutil
import socket
import sys

from . import __version__
from .checks import Report, run
from .dns import collect, normalise_domain, valid_domain
from .quick import build_pdf as quick_pdf
from .quick import render_html as quick_html
from .service import audit_domain


def _progress(msg: str) -> None:
    print(f"  · {msg}", file=sys.stderr, flush=True)


def cmd_check(args) -> int:
    try:
        report, paths = audit_domain(args.domain, out=args.out, pdf=not args.no_pdf, progress=_progress)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print("")
    print(f"  Score: {report.overall}/100  Grade: {report.grade}  "
          f"Critical: {sum(1 for c in report.checks if c.status == 'fail')}  "
          f"Warnings: {sum(1 for c in report.checks if c.status == 'warn')}")
    print(f"  Report: {paths.get('html')}")
    if paths.get("pdf"):
        print(f"  PDF:    {paths['pdf']}")
    print(f"  DNS fixes: {os.path.join(paths['dir'], 'fixes')}")
    return 0


def cmd_quick(args) -> int:
    domain = normalise_domain(args.domain)
    if not valid_domain(domain):
        print("Error: enter a valid domain.", file=sys.stderr)
        return 2
    _progress(f"Collecting DNS for {domain} …")
    report = run(domain, collect(domain))
    outdir = os.path.join(args.out, f"{domain}-quick")
    os.makedirs(outdir, exist_ok=True)
    html_path = os.path.join(outdir, "quick.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(quick_html(report))
    print(f"\n  Quick report: {html_path}")
    if not args.no_pdf:
        p = quick_pdf(report, os.path.join(outdir, "quick.pdf"))
        if p:
            print(f"  Quick PDF:    {p}")
    print(f"  Score: {report.overall}/100 ({report.grade})")
    return 0


def cmd_monitor(args) -> int:
    from .monitor import run as run_monitor

    out = args.out if args.out != "reports" else os.path.join("reports", "monitor")
    res = run_monitor(args.file, out, limit=args.limit, progress=_progress)
    print(f"\n  {len(res['rows'])} domain(s) processed")
    for row in res["rows"]:
        print(f"  {row.get('domain',''):<32} {str(row.get('score','')):>5}  {str(row.get('delta','')):>6}  "
              f"fixed {row.get('fixed','')}  new {row.get('new','')}")
    print(f"\n  Summary: {res['markdown']}")
    print(f"  Drafts:  {os.path.join(out, 'drafts')}")
    return 0


def cmd_serve(args) -> int:
    from .webui import serve

    serve(host=args.host, port=args.port, out=args.out, token=args.token)
    return 0


def cmd_doctor(args) -> int:
    checks = []

    def ok(name, value, good=True):
        checks.append((name, value, good))

    ok("Python", sys.version.split()[0], sys.version_info >= (3, 10))
    for mod in ("requests", "bs4", "lxml", "PIL"):
        try:
            m = importlib.import_module(mod)
            ok(mod, getattr(m, "__version__", "installed"), True)
        except Exception:
            ok(mod, "MISSING", False)
    for binary, label in (("dig", "dig (DNS)"),
                          ("soffice", "LibreOffice (PDF)"), ("pdfunite", "pdfunite")):
        p = shutil.which(binary)
        ok(label, p or "MISSING", bool(p))
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=3).close()
        ok("DNS network", "reachable", True)
    except Exception:
        ok("DNS network", "unreachable", False)
    try:
        total, used, free = shutil.disk_usage(os.path.abspath("."))
        ok("Disk free", f"{free/1e9:.1f} GB", free > 1e9)
    except Exception:
        pass
    print("MailHealth environment check\n")
    width = max(len(n) for n, _, _ in checks) + 2
    for name, value, good in checks:
        print(f"  [{'OK  ' if good else 'FAIL'}] {name:<{width}} {value}")
    print()
    return 0 if all(g for _, _, g in checks) else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="mailhealth", description="Email deliverability & domain trust audits.")
    p.add_argument("--version", action="version", version=f"MailHealth {__version__}")
    sub = p.add_subparsers(dest="command")

    c = sub.add_parser("check", help="audit a domain")
    c.add_argument("domain")
    c.add_argument("--out", default="reports")
    c.add_argument("--no-pdf", action="store_true")
    c.set_defaults(func=cmd_check)

    q = sub.add_parser("quick", help="one-page report for outreach")
    q.add_argument("domain")
    q.add_argument("--out", default="reports")
    q.add_argument("--no-pdf", action="store_true")
    q.set_defaults(func=cmd_quick)

    m = sub.add_parser("monitor", help="re-check a list of domains and draft emails")
    m.add_argument("file")
    m.add_argument("--out", default="reports")
    m.add_argument("--limit", type=int, default=0)
    m.set_defaults(func=cmd_monitor)

    s = sub.add_parser("serve", help="run the local web app")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8090)
    s.add_argument("--out", default="reports")
    s.add_argument("--token", default="")
    s.set_defaults(func=cmd_serve)

    d = sub.add_parser("doctor", help="check the environment")
    d.set_defaults(func=cmd_doctor)
    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
