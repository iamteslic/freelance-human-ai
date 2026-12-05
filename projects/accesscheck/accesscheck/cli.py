"""AccessCheck CLI."""
from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .engine import Report, run
from .quick import build_pdf as quick_pdf
from .quick import render_html as quick_html
from .service import audit_domain
from auditlift.config import AuditOptions


def _p(msg):
    print(f"  · {msg}", file=sys.stderr, flush=True)


def cmd_check(args) -> int:
    try:
        report, paths = audit_domain(args.url, out=args.out, pdf=not args.no_pdf, progress=_p)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print("")
    print(f"  Score: {report.overall}/100  Grade: {report.grade}  "
          f"Critical: {sum(1 for f in report.findings if f.status == 'fail')}  "
          f"Statement: {'found' if report.statement.found else 'missing'}")
    print(f"  Report: {paths.get('html')}")
    if paths.get("pdf"):
        print(f"  PDF:    {paths['pdf']}")
    print(f"  Fixes:  {os.path.join(paths['dir'], 'fixes')}")
    return 0


def cmd_quick(args) -> int:
    opts = AuditOptions(max_pages=12, pdf=False, formats="json", charts=False, fixpack=False, delay=0.2)
    report = run(args.url, opts, progress=_p)
    outdir = os.path.join(args.out, f"{report.domain}-quick")
    os.makedirs(outdir, exist_ok=True)
    hp = os.path.join(outdir, "quick.html")
    with open(hp, "w", encoding="utf-8") as fh:
        fh.write(quick_html(report))
    print(f"\n  Quick report: {hp}")
    if not args.no_pdf:
        p = quick_pdf(report, os.path.join(outdir, "quick.pdf"))
        if p:
            print(f"  Quick PDF:    {p}")
    print(f"  Score: {report.overall}/100 ({report.grade})")
    return 0


def cmd_serve(args) -> int:
    from .webui import serve
    serve(host=args.host, port=args.port, out=args.out, token=args.token)
    return 0


def cmd_doctor(args) -> int:
    import importlib
    import shutil
    checks = [("Python", sys.version.split()[0], sys.version_info >= (3, 10))]
    for mod in ("requests", "bs4", "lxml"):
        try:
            m = importlib.import_module(mod); checks.append((mod, getattr(m, "__version__", "ok"), True))
        except Exception:
            checks.append((mod, "MISSING", False))
    for b, label in (("soffice", "LibreOffice"), ("pdfunite", "pdfunite")):
        p = shutil.which(b); checks.append((label, p or "MISSING", bool(p)))
    print("AccessCheck environment\n")
    for n, v, ok in checks:
        print(f"  [{'OK  ' if ok else 'FAIL'}] {n:<14} {v}")
    return 0 if all(x[2] for x in checks) else 1


def build_parser():
    p = argparse.ArgumentParser(prog="accesscheck", description="EAA/WCAG readiness reviews.")
    p.add_argument("--version", action="version", version=f"AccessCheck {__version__}")
    sub = p.add_subparsers(dest="command")
    c = sub.add_parser("check", help="full readiness review")
    c.add_argument("url")
    c.add_argument("--out", default="reports")
    c.add_argument("--no-pdf", action="store_true")
    c.set_defaults(func=cmd_check)
    q = sub.add_parser("quick", help="one-page outreach report")
    q.add_argument("url")
    q.add_argument("--out", default="reports")
    q.add_argument("--no-pdf", action="store_true")
    q.set_defaults(func=cmd_quick)
    sv = sub.add_parser("serve", help="run the local web app")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8092)
    sv.add_argument("--out", default="reports")
    sv.add_argument("--token", default="")
    sv.set_defaults(func=cmd_serve)

    d = sub.add_parser("doctor", help="environment check")
    d.set_defaults(func=cmd_doctor)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if not getattr(args, "command", None):
        build_parser().print_help(); return 0
    try:
        return args.func(args)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr); return 1
