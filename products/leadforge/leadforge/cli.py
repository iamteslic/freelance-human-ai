"""LeadForge CLI."""
from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .engine import scan


def _p(msg):
    print(f"  · {msg}", file=sys.stderr, flush=True)


def cmd_scan(args) -> int:
    res = scan(args.place, args.category, limit=args.limit, out=args.out,
               with_access=not args.no_access, with_blacklists=args.blacklists,
               workers=args.workers, pdf=not args.no_pdf, progress=_p)
    rows = res["prospects"]
    print("")
    print(f"  {len(rows)} prospects with websites")
    print(f"  {'#':>3}  {'Digital':>7}  {'Web':>4}  {'Email':>5}  {'Access':>6}  BUSINESS")
    for i, p in enumerate(rows, 1):
        print(f"  {i:>3}  {p.digital_score:>7.0f}  {p.website_score if p.website_score is not None else '-':>4}  "
              f"{p.email_score if p.email_score is not None else '-':>5}  "
              f"{p.access_score if p.access_score is not None else '-':>6}  {p.name[:40]}")
    print(f"\n  Leaderboard: {res['html']}")
    print(f"  CSV:         {res['csv']}")
    print(f"  Snapshots:   {os.path.join(res['dir'], 'snapshots')}")
    print(f"  Drafts:      {os.path.join(res['dir'], 'drafts')}")
    return 0


def cmd_serve(args) -> int:
    from .webui import serve
    serve(host=args.host, port=args.port, out=args.out)
    return 0


def cmd_doctor(args) -> int:
    import importlib
    checks = [("Python", sys.version.split()[0], sys.version_info >= (3, 10))]
    for mod in ("requests", "bs4", "lxml"):
        try:
            m = importlib.import_module(mod); checks.append((mod, getattr(m, "__version__", "ok"), True))
        except Exception:
            checks.append((mod, "MISSING", False))
    print("LeadForge environment\n")
    for n, v, ok in checks:
        print(f"  [{'OK  ' if ok else 'FAIL'}] {n:<10} {v}")
    print("\n  Requires the sibling projects: auditlift, mailhealth, accesscheck.")
    return 0 if all(x[2] for x in checks) else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="leadforge", description="Find local businesses and score digital trust.")
    p.add_argument("--version", action="version", version=f"LeadForge {__version__}")
    sub = p.add_subparsers(dest="command")
    s = sub.add_parser("scan", help="scan a city/category")
    s.add_argument("place")
    s.add_argument("--category", default="dentist")
    s.add_argument("--limit", type=int, default=8)
    s.add_argument("--out", default="leads")
    s.add_argument("--no-access", action="store_true", help="skip the accessibility crawl (faster)")
    s.add_argument("--blacklists", action="store_true", help="include DNSBL checks in the email audit")
    s.add_argument("--workers", type=int, default=2, help="parallel analyses (default 2)")
    s.add_argument("--no-pdf", action="store_true", help="skip PDF snapshots")
    s.set_defaults(func=cmd_scan)
    sv = sub.add_parser("serve", help="run the local web app")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8093)
    sv.add_argument("--out", default="leads")
    sv.set_defaults(func=cmd_serve)

    d = sub.add_parser("doctor", help="environment check")
    d.set_defaults(func=cmd_doctor)
    args = p.parse_args(argv)
    if not getattr(args, "command", None):
        p.print_help(); return 0
    try:
        return args.func(args)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
