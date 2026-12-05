"""Command-line interface."""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from typing import Dict, List, Optional

from . import __version__
from .config import AuditOptions, Brand
from .engine import audit, slug
from .models import AuditResult


def _progress(msg: str) -> None:
    print(f"  · {msg}", file=sys.stderr, flush=True)


def _brand(args) -> Brand:
    return Brand.load(args.brand) if getattr(args, "brand", None) else Brand()


def cmd_audit(args) -> int:
    brand = _brand(args)
    opts = AuditOptions.load(args.config) if args.config else AuditOptions()
    opts.max_pages = args.pages
    opts.pdf = not args.no_pdf
    opts.formats = args.formats
    opts.charts = not args.no_charts
    if args.json_only:
        opts.formats = "json"
        opts.pdf = False
        opts.charts = False
        opts.fixpack = False
    opts.output_dir = args.out
    if args.company:
        opts.company = args.company
    if args.contact:
        opts.contact = args.contact
    if args.competitors:
        opts.competitors = [c.strip() for c in args.competitors.split(",") if c.strip()]
    if args.fast:
        opts.max_links_to_check = 12
        opts.max_resource_checks = 8
        opts.delay = 0.15
    if args.thorough:
        opts.max_pages = max(opts.max_pages, args.pages or 40)
        opts.check_external_links = True
    result, paths = audit(args.url, opts, brand, _progress)
    print("")
    print(f"  Score: {result.overall}/100  Grade: {result.grade}  Pages: {result.page_count}  "
          f"Issues: {sum(1 for c in result.checks if c.status in ('fail','warn'))}")
    print(f"  Report: {paths.get('html') or paths.get('json')}")
    if paths.get("pdf"):
        print(f"  PDF:    {paths['pdf']}")
    print(f"  Fixes:  {os.path.join(paths['dir'], 'fixes')}")
    return 0


def cmd_batch(args) -> int:
    brand = _brand(args)
    base = AuditOptions.load(args.config) if args.config else AuditOptions()
    urls = _read_targets(args.file)
    if not urls:
        print("No URLs found.", file=sys.stderr)
        return 1
    if args.limit:
        urls = urls[: args.limit]
    results = []
    summary = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] {url}", file=sys.stderr, flush=True)
        opts = AuditOptions(**base.to_dict())
        opts.max_pages = args.pages
        opts.pdf = not args.no_pdf
        opts.formats = args.formats
        opts.charts = not args.no_charts
        if args.json_only:
            opts.formats = "json"
            opts.pdf = False
            opts.charts = False
            opts.fixpack = False
        opts.output_dir = args.out
        if args.company:
            opts.company = args.company
        try:
            res, paths = audit(url, opts, brand, _progress)
            summary.append({
                "url": res.final_url,
                "score": res.overall,
                "grade": res.grade,
                "fails": sum(1 for c in res.checks if c.status == "fail"),
                "html": paths.get("html", ""),
                "pdf": paths.get("pdf", ""),
            })
        except Exception as exc:
            summary.append({"url": url, "score": "", "grade": "ERROR", "fails": "", "html": "", "pdf": str(exc)})
            print(f"  ! {exc}", file=sys.stderr)
    out_csv = os.path.join(args.out, f"batch-{time.strftime('%Y%m%d-%H%M')}.csv")
    os.makedirs(args.out, exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["url", "score", "grade", "fails", "html", "pdf"])
        w.writeheader()
        w.writerows(summary)
    print(f"\nBatch summary: {out_csv}")
    return 0


def _read_targets(path: str) -> List[str]:
    if not os.path.exists(path):
        return [path] if "." in path else []
    urls: List[str] = []
    with open(path, "r", encoding="utf-8-sig") as fh:
        if path.lower().endswith(".csv"):
            for row in csv.DictReader(fh):
                for key in ("url", "website", "domain", "site", "Website"):
                    if row.get(key):
                        urls.append(row[key].strip())
                        break
        else:
            for line in fh:
                line = line.strip().split(",")[0]
                if line and not line.startswith("#"):
                    urls.append(line)
    return list(dict.fromkeys(urls))


def cmd_leads(args) -> int:
    from . import leads as leadmod

    print(f"Searching OpenStreetMap for “{args.category}” near {args.place} …", file=sys.stderr)
    found = leadmod.find(args.place, args.category, limit=args.limit,
                         require_website=not args.no_website)
    if not found:
        print("No businesses with websites found. Try a larger --limit or another category.", file=sys.stderr)
        return 1
    print(f"  {len(found)} leads with websites", file=sys.stderr)
    if args.enrich:
        print(f"  Enriching up to {args.enrich} websites (email, phone, tech) …", file=sys.stderr)
        leadmod.enrich(found, limit=args.enrich, delay=0.3)
    paths = leadmod.save(found, args.out, f"{args.category}-{slug(args.place)}")
    print(f"  CSV:  {paths['csv']}")
    print(f"  JSON: {paths['json']}")
    if args.quick:
        from . import quick as quickmod
        from . import outreach as outreachmod

        brand = _brand(args)
        base = AuditOptions.load(args.config) if args.config else AuditOptions()
        qdir = os.path.join(args.out, "quick")
        os.makedirs(qdir, exist_ok=True)
        made = 0
        for lead in found[: args.quick]:
            if not lead.website:
                continue
            print(f"  Quick report for {lead.website} …", file=sys.stderr)
            opts = AuditOptions(**base.to_dict())
            opts.max_pages = 3
            opts.pdf = False
            opts.formats = "json"
            opts.charts = True
            opts.watermark = False
            opts.output_dir = os.path.join(qdir, slug(lead.website))
            try:
                res, rpaths = audit(lead.website, opts, brand, None)
                gauge = os.path.join(rpaths["dir"], "score-gauge-dark.png")
                base_name = slug(lead.website)
                hpath = os.path.join(qdir, f"{base_name}-quick.html")
                ppath = os.path.join(qdir, f"{base_name}-quick.pdf")
                with open(hpath, "w", encoding="utf-8") as fh:
                    fh.write(quickmod.render_html(res, brand, gauge))
                pdf = quickmod.build_pdf(res, brand, gauge, ppath)
                draft = outreachmod.save_draft(lead, res, brand, os.path.join(args.out, "drafts"))
                print(f"    draft: {draft['txt']}", file=sys.stderr)
                lead.score = res.overall
                made += 1
                print(f"    {res.overall}/100  {pdf or hpath}", file=sys.stderr)
            except Exception as exc:
                print(f"    failed: {exc}", file=sys.stderr)
        leadmod.save(found, args.out, f"{args.category}-{slug(args.place)}-quick")
        print(f"  {made} quick report(s) in {qdir}")

    if args.audit:
        brand = _brand(args)
        base = AuditOptions.load(args.config) if args.config else AuditOptions()
        audited = 0
        for lead in found[: args.audit]:
            if not lead.website:
                continue
            print(f"  Auditing {lead.website} …", file=sys.stderr)
            opts = AuditOptions(**base.to_dict())
            opts.max_pages = args.pages
            opts.pdf = not args.no_pdf
            opts.formats = args.formats
            opts.output_dir = os.path.join(args.out, "reports")
            opts.company = lead.name
            try:
                res, rpaths = audit(lead.website, opts, brand, None)
                lead.score = res.overall
                audited += 1
                print(f"    {res.overall}/100  {rpaths.get('pdf') or rpaths.get('html')}", file=sys.stderr)
            except Exception as exc:
                print(f"    failed: {exc}", file=sys.stderr)
        leadmod.save(found, args.out, f"{args.category}-{slug(args.place)}-audited")
        print(f"  Audited {audited} lead(s).")
    return 0


def cmd_serve(args) -> int:
    from .webui import serve

    serve(host=args.host, port=args.port, out=args.out, brand_path=args.brand,
          token=args.token, demo=not args.no_demo)
    return 0


def cmd_init(args) -> int:
    os.makedirs(args.dir, exist_ok=True)
    brand_path = os.path.join(args.dir, "brand.json")
    if not os.path.exists(brand_path):
        with open(brand_path, "w", encoding="utf-8") as fh:
            json.dump(Brand().to_dict(), fh, indent=2, ensure_ascii=False)
    cfg_path = os.path.join(args.dir, "config.json")
    if not os.path.exists(cfg_path):
        with open(cfg_path, "w", encoding="utf-8") as fh:
            json.dump(AuditOptions().to_dict(), fh, indent=2, ensure_ascii=False)
    for sub in ("reports", "leads", "samples"):
        os.makedirs(os.path.join(args.dir, sub), exist_ok=True)
    print(f"Initialised in {os.path.abspath(args.dir)}")
    print("  brand.json   — white-label name, colours, contacts, CTA")
    print("  config.json  — default crawl and output settings")
    return 0


def cmd_monitor(args) -> int:
    from .monitor import run_monitor

    brand = _brand(args)
    base = AuditOptions.load(args.config) if args.config else AuditOptions()
    base.max_pages = args.pages
    base.pdf = True
    base.formats = "html,pdf,json"
    out = args.out if args.out != "reports" else os.path.join("reports", "monitor")
    print(f"Re-auditing clients from {args.file} …", file=sys.stderr)
    result = run_monitor(
        args.file, out, brand, base, limit=args.limit,
        progress=lambda m: print("  " + m, file=sys.stderr),
    )
    rows = result["rows"]
    print(f"\n  {len(rows)} client(s) processed")
    for row in rows:
        delta = row.get("delta")
        d = f"{delta:+.1f}" if isinstance(delta, (int, float)) else "n/a"
        print(f"  {str(row.get('company') or row.get('url'))[:36]:<36} {row.get('score','')!s:>5}  {d:>6}  "
              f"fixed {row.get('fixed','')}  new {row.get('new','')}")
    print(f"\n  Summary: {result['markdown']}")
    print(f"  CSV:     {result['summary']}")
    print(f"  Drafts:  {os.path.join(out, 'drafts')}")
    return 0


def cmd_rank(args) -> int:
    from .rank import run_rank

    brand = _brand(args)
    print(f"Ranking “{args.category}” websites near {args.place} …", file=sys.stderr)
    out = run_rank(
        args.place, args.category, brand, args.out,
        limit=args.limit, enrich_n=args.enrich, pages=args.pages,
        progress=lambda m: print("  " + m, file=sys.stderr),
    )
    rows = out["rows"]
    print(f"\n  {len(rows)} sites ranked")
    print(f"  {'#':>3}  {'Score':>5}  {'Business':<38} AI")
    for r in rows[:12]:
        print(f"  {r['rank']:>3}  {r['score']:>5.0f}  {r['name'][:38]:<38} {r['ai']:.0f}")
    print(f"\n  Leaderboard: {out['html']}")
    print(f"  CSV:         {out['csv']}")
    return 0


def cmd_quick(args) -> int:
    from . import quick as quickmod

    brand = _brand(args)
    opts = AuditOptions.load(args.config) if args.config else AuditOptions()
    opts.max_pages = args.pages
    opts.pdf = False
    opts.formats = "json"
    opts.charts = True
    opts.output_dir = args.out
    opts.company = args.company or ""
    if args.brand:
        pass
    result, paths = audit(args.url, opts, brand, _progress)
    outdir = paths["dir"]
    gauge = os.path.join(outdir, "score-gauge-dark.png")
    html_doc = quickmod.render_html(result, brand, gauge)
    html_path = os.path.join(outdir, "quick.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(html_doc)
    print(f"\n  Quick report: {html_path}")
    if not args.no_pdf:
        pdf_path = quickmod.build_pdf(result, brand, gauge, os.path.join(outdir, "quick.pdf"))
        if pdf_path:
            print(f"  Quick PDF:    {pdf_path}")
        else:
            print("  PDF unavailable (LibreOffice missing); use the HTML version.")
    print(f"  Score: {result.overall}/100 ({result.grade})")
    return 0


def cmd_doctor(args) -> int:
    import importlib
    import shutil
    import socket

    checks = []

    def ok(name, value, good=True):
        checks.append((name, value, good))

    ok("Python", sys.version.split()[0], sys.version_info >= (3, 10))
    for mod in ("requests", "bs4", "lxml", "matplotlib", "PIL"):
        try:
            m = importlib.import_module(mod)
            ok(mod, getattr(m, "__version__", "installed"), True)
        except Exception:
            ok(mod, "MISSING", False)
    for binary, label in (("soffice", "LibreOffice (PDF)"), ("pdfunite", "pdfunite (merge)"),
                          ("dig", "dig (DNS)"), ("openssl", "openssl (TLS)")):
        path = shutil.which(binary)
        ok(label, path or "MISSING", bool(path))
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=4).close()
        ok("Internet", "reachable", True)
    except Exception as exc:
        ok("Internet", f"unreachable ({type(exc).__name__})", False)
    try:
        import shutil as sh
        total, used, free = sh.disk_usage(os.path.abspath("."))
        ok("Disk free", f"{free/1e9:.1f} GB", free > 1e9)
    except Exception:
        pass
    ok("Reports dir", os.path.abspath("reports"), os.path.isdir("reports"))
    width = max(len(n) for n, _, _ in checks) + 2
    print("AuditLift environment check\n")
    for name, value, good in checks:
        mark = "OK  " if good else "FAIL"
        print(f"  [{mark}] {name:<{width}} {value}")
    bad = [c for c in checks if not c[2]]
    print()
    if bad:
        print(f"{len(bad)} issue(s) found. PDF needs LibreOffice; the HTML report works without it.")
        return 1
    print("Everything needed for HTML + PDF audits is available.")
    return 0


def cmd_badge(args) -> int:
    from .badge import from_report

    brand = Brand.load(args.brand) if args.brand else Brand()
    paths = from_report(args.report, args.out, brand_name=brand.name, url=args.url or brand.website)
    print(f"  SVG:     {paths['svg']}")
    print(f"  PNG:     {paths['png']}")
    print(f"  Snippet: {paths['snippet']}")
    return 0


def cmd_landing(args) -> int:
    from .webui import landing_html

    brand = Brand.load(args.brand) if args.brand else Brand()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    html_doc = landing_html(brand, [], endpoint=args.endpoint, static=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(html_doc)
    print(f"Landing page written to {args.out}")
    return 0


def cmd_compare(args) -> int:
    a = json.load(open(args.before, encoding="utf-8"))
    b = json.load(open(args.after, encoding="utf-8"))
    ca = {c["id"]: c for c in a.get("checks", [])}
    cb = {c["id"]: c for c in b.get("checks", [])}
    print(f"{'Metric':<28}{'Before':>10}{'After':>10}{'Delta':>10}")
    print("-" * 58)
    print(f"{'Overall':<28}{a.get('overall'):>10}{b.get('overall'):>10}{b.get('overall')-a.get('overall'):>+10.1f}")
    for key in ("seo", "ai", "perf", "security", "a11y", "content", "compliance"):
        sa = next((c["score"] for c in a.get("categories", []) if c["key"] == key), None)
        sb = next((c["score"] for c in b.get("categories", []) if c["key"] == key), None)
        if sa is None or sb is None:
            continue
        print(f"{key:<28}{sa:>10.0f}{sb:>10.0f}{sb-sa:>+10.1f}")
    fixed = [cid for cid in ca if ca[cid]["status"] in ("fail", "warn") and cb.get(cid, {}).get("status") == "pass"]
    broke = [cid for cid in ca if ca[cid]["status"] == "pass" and cb.get(cid, {}).get("status") in ("fail", "warn")]
    print(f"\nFixed: {len(fixed)}   New issues: {len(broke)}")
    for cid in fixed[:20]:
        print(f"  + {cid}")
    for cid in broke[:20]:
        print(f"  - {cid}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="auditlift",
        description="AuditLift — white-label website health and AI-readiness audits.",
    )
    p.add_argument("--version", action="version", version=f"AuditLift {__version__}")
    sub = p.add_subparsers(dest="command")

    def common(sp):
        sp.add_argument("--brand", help="brand.json for white-label reports")
        sp.add_argument("--config", help="config.json with default options")
        sp.add_argument("--out", default="reports", help="output directory (default: reports)")
        sp.add_argument("--pages", type=int, default=20, help="max pages to crawl (default: 20)")
        sp.add_argument("--no-pdf", action="store_true", help="skip PDF generation")
        sp.add_argument("--no-charts", action="store_true", help="skip chart images")
        sp.add_argument("--json-only", action="store_true", help="only write report.json (fast batch mode)")
        sp.add_argument("--formats", default="html,pdf,json")
        sp.add_argument("--company", default="", help="client name shown on the report")
        sp.add_argument("--contact", default="", help="client contact shown on the report")
        sp.add_argument("--competitors", default="", help="comma-separated competitor URLs (Deep tier)")

    a = sub.add_parser("audit", help="audit one website")
    a.add_argument("url")
    common(a)
    a.add_argument("--fast", action="store_true", help="fewer link and asset checks")
    a.add_argument("--thorough", action="store_true", help="crawl more pages and check external links")
    a.set_defaults(func=cmd_audit)

    b = sub.add_parser("batch", help="audit a list of websites")
    b.add_argument("file", help="txt or csv file with URLs")
    common(b)
    b.add_argument("--limit", type=int, default=0)
    b.set_defaults(func=cmd_batch)

    l = sub.add_parser("leads", help="find local businesses from OpenStreetMap")
    l.add_argument("place", help="city, region or address")
    l.add_argument("--category", default="dentist",
                   help=f"one of: {', '.join(sorted(__import__('auditlift.leads', fromlist=['CATEGORIES']).CATEGORIES))}")
    l.add_argument("--limit", type=int, default=80)
    l.add_argument("--no-website", action="store_true", help="include businesses without a website")
    l.add_argument("--enrich", type=int, default=0, help="visit N websites to extract emails/phones")
    l.add_argument("--audit", type=int, default=0, help="audit the first N leads with websites")
    l.add_argument("--quick", type=int, default=0, help="write one-page outreach PDFs for the first N leads")
    common(l)
    l.set_defaults(func=cmd_leads)

    s = sub.add_parser("serve", help="run the local web app (landing page + audit form)")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8080)
    s.add_argument("--out", default="reports")
    s.add_argument("--brand")
    s.add_argument("--token", default="", help="require this token for POST /api/audit")
    s.add_argument("--no-demo", action="store_true")
    s.set_defaults(func=cmd_serve)

    i = sub.add_parser("init", help="create brand.json and config.json")
    i.add_argument("--dir", default=".")
    i.set_defaults(func=cmd_init)

    mon = sub.add_parser("monitor", help="re-audit clients and draft progress emails")
    mon.add_argument("file", help="CSV/JSON with url, company, email columns")
    mon.add_argument("--out", default="reports")
    mon.add_argument("--pages", type=int, default=15)
    mon.add_argument("--limit", type=int, default=0)
    mon.add_argument("--brand")
    mon.add_argument("--config")
    mon.set_defaults(func=cmd_monitor)

    rk = sub.add_parser("rank", help="rank local businesses by AI readiness")
    rk.add_argument("place")
    rk.add_argument("--category", default="dentist")
    rk.add_argument("--limit", type=int, default=20)
    rk.add_argument("--enrich", type=int, default=0)
    rk.add_argument("--pages", type=int, default=1)
    rk.add_argument("--out", default="leads")
    rk.add_argument("--brand")
    rk.set_defaults(func=cmd_rank)

    q = sub.add_parser("quick", help="one-page audit for cold outreach")
    q.add_argument("url")
    q.add_argument("--pages", type=int, default=5)
    q.add_argument("--out", default="reports")
    q.add_argument("--brand")
    q.add_argument("--config")
    q.add_argument("--company", default="")
    q.add_argument("--no-pdf", action="store_true")
    q.set_defaults(func=cmd_quick)

    doc = sub.add_parser("doctor", help="check the local environment")
    doc.set_defaults(func=cmd_doctor)

    bd = sub.add_parser("badge", help="generate an embeddable AI-readiness badge")
    bd.add_argument("report", help="path to report.json")
    bd.add_argument("--out", default="badge")
    bd.add_argument("--brand")
    bd.add_argument("--url", default="")
    bd.set_defaults(func=cmd_badge)

    lg = sub.add_parser("landing", help="write a static landing page")
    lg.add_argument("--out", default="landing/index.html")
    lg.add_argument("--brand")
    lg.add_argument("--endpoint", default="", help="API endpoint for the audit form")
    lg.set_defaults(func=cmd_landing)

    c = sub.add_parser("compare", help="compare two report.json files")
    c.add_argument("before")
    c.add_argument("after")
    c.set_defaults(func=cmd_compare)

    return p


def main(argv: Optional[List[str]] = None) -> int:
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
