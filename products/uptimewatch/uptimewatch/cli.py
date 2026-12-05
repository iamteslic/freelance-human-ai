"""UptimeWatch CLI."""
from __future__ import annotations

import argparse
import os
import sys
import time
from email.message import EmailMessage

from . import __version__, db
from .checker import check
from .report import render


def _progress(msg: str) -> None:
    print(f"  · {msg}", file=sys.stderr, flush=True)


def _draft_alert(name: str, url: str, email: str, subject: str, body: str) -> str:
    outdir = "alerts"
    os.makedirs(outdir, exist_ok=True)
    safe = "".join(ch if ch.isalnum() or ch in ".-_" else "_" for ch in url)[:80]
    path = os.path.join(outdir, f"{safe}.eml")
    msg = EmailMessage()
    msg["To"] = email
    msg["From"] = "UptimeWatch <alerts@uptimewatch.example>"
    msg["Subject"] = subject
    msg.set_content(f"{body}\n\nMonitor: {name}\nURL: {url}")
    with open(path, "wb") as fh:
        fh.write(msg.as_bytes())
    return path


def cmd_add(args) -> int:
    con = db.connect(args.db)
    mid = db.add(con, args.url, args.name, args.email)
    print(f"  Added monitor #{mid}: {args.url}")
    return 0


def cmd_list(args) -> int:
    con = db.connect(args.db)
    rows = db.list_monitors(con)
    if not rows:
        print("  No monitors. Add one: python3 -m uptimewatch add https://example.com")
        return 0
    print(f"  {'ID':>3}  {'URL':<45} NAME")
    for m in rows:
        print(f"  {m['id']:>3}  {m['url'][:45]:<45} {m['name'][:30]}")
    return 0


def cmd_remove(args) -> int:
    con = db.connect(args.db)
    db.remove(con, args.id)
    print(f"  Removed monitor #{args.id}")
    return 0


def cmd_check(args) -> int:
    con = db.connect(args.db)
    monitors = db.list_monitors(con)
    if args.id:
        monitors = [m for m in monitors if m["id"] == args.id]
    if not monitors:
        print("  No monitors to check.", file=sys.stderr)
        return 1
    failures = 0
    for m in monitors:
        _progress(f"Checking {m['url']} …")
        prev = db.last_hash(con, m["id"])
        result = check(m["url"], previous_hash=prev, timeout=args.timeout)
        db.record(con, m["id"], result)
        state = "UP" if result.ok else "DOWN"
        print(f"  {state:<4} {m['url'][:50]:<50} {result.status or '—'} {result.ms} ms"
              + (f" SSL {result.ssl_days}d" if result.ssl_days is not None else ""))
        if not result.ok:
            failures += 1
            path = _draft_alert(m["name"] or m["url"], m["url"], m["email"],
                                f"[DOWN] {m['name'] or m['url']}",
                                f"The site returned {result.status or 'an error'}.\n\n{result.error}")
            print(f"       alert draft: {path}", file=sys.stderr)
        elif result.ssl_days is not None and result.ssl_days <= 14:
            path = _draft_alert(m["name"] or m["url"], m["url"], m["email"],
                                f"[SSL] {m['name'] or m['url']} expires in {result.ssl_days} days",
                                "Renew the TLS certificate now.")
            print(f"       SSL alert draft: {path}", file=sys.stderr)
    return 0 if failures == 0 else 2


def cmd_report(args) -> int:
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, "uptime.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render(args.db, days=args.days))
    print(f"  Dashboard: {os.path.abspath(path)}")
    return 0


def cmd_watch(args) -> int:
    print(f"  Watching every {args.interval}s. Ctrl+C to stop.")
    try:
        while True:
            cmd_check(argparse.Namespace(db=args.db, id=None, timeout=args.timeout))
            if args.report:
                cmd_report(argparse.Namespace(db=args.db, out=args.out, days=args.days))
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\n  Stopped.")
    return 0


def cmd_serve(args) -> int:
    from .webui import serve

    serve(host=args.host, port=args.port, db_path=args.db, out=args.out, days=args.days)
    return 0


def cmd_doctor(args) -> int:
    import importlib
    import shutil

    checks = []
    checks.append(("Python", sys.version.split()[0], sys.version_info >= (3, 10)))
    try:
        import requests

        checks.append(("requests", requests.__version__, True))
    except Exception:
        checks.append(("requests", "MISSING", False))
    checks.append(("SQLite", "built-in", True))
    checks.append(("Disk free", f"{shutil.disk_usage('.').free/1e9:.1f} GB", shutil.disk_usage('.').free > 1e9))
    print("UptimeWatch environment check\n")
    for name, value, good in checks:
        print(f"  [{'OK  ' if good else 'FAIL'}] {name:<12} {value}")
    return 0 if all(g for _, _, g in checks) else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="uptimewatch", description="Website uptime, SSL and content monitoring.")
    p.add_argument("--version", action="version", version=f"UptimeWatch {__version__}")
    sub = p.add_subparsers(dest="command")

    def common(sp):
        sp.add_argument("--db", default="uptime.db")

    a = sub.add_parser("add", help="add a monitor")
    a.add_argument("url")
    a.add_argument("--name", default="")
    a.add_argument("--email", default="")
    common(a)
    a.set_defaults(func=cmd_add)

    l = sub.add_parser("list", help="list monitors")
    common(l)
    l.set_defaults(func=cmd_list)

    r = sub.add_parser("remove", help="remove a monitor")
    r.add_argument("id", type=int)
    common(r)
    r.set_defaults(func=cmd_remove)

    c = sub.add_parser("check", help="run checks now")
    c.add_argument("--id", type=int, default=0)
    c.add_argument("--timeout", type=float, default=15)
    common(c)
    c.set_defaults(func=cmd_check)

    rep = sub.add_parser("report", help="write the HTML dashboard")
    rep.add_argument("--out", default="reports")
    rep.add_argument("--days", type=int, default=30)
    common(rep)
    rep.set_defaults(func=cmd_report)

    w = sub.add_parser("watch", help="check on an interval")
    w.add_argument("--interval", type=int, default=300)
    w.add_argument("--timeout", type=float, default=15)
    w.add_argument("--report", action="store_true")
    w.add_argument("--out", default="reports")
    w.add_argument("--days", type=int, default=30)
    common(w)
    w.set_defaults(func=cmd_watch)

    s = sub.add_parser("serve", help="serve the dashboard")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8091)
    s.add_argument("--out", default="reports")
    s.add_argument("--days", type=int, default=30)
    common(s)
    s.set_defaults(func=cmd_serve)

    d = sub.add_parser("doctor", help="environment check")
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
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
