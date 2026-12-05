"""SQLite storage for UptimeWatch."""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

SCHEMA = """
CREATE TABLE IF NOT EXISTS monitors (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  url TEXT NOT NULL UNIQUE,
  name TEXT DEFAULT '',
  email TEXT DEFAULT '',
  created TEXT NOT NULL,
  active INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS checks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  monitor_id INTEGER NOT NULL,
  ts TEXT NOT NULL,
  ok INTEGER NOT NULL,
  status INTEGER DEFAULT 0,
  ms INTEGER DEFAULT 0,
  ssl_days INTEGER,
  error TEXT DEFAULT '',
  hash TEXT DEFAULT '',
  changed INTEGER DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_checks_monitor_ts ON checks(monitor_id, ts);
"""


def connect(path: str = "uptime.db") -> sqlite3.Connection:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def add(con, url: str, name: str = "", email: str = "") -> int:
    cur = con.execute(
        "INSERT INTO monitors(url,name,email,created,active) VALUES(?,?,?,?,1) "
        "ON CONFLICT(url) DO UPDATE SET name=excluded.name, email=excluded.email, active=1",
        (url, name, email, datetime.now(timezone.utc).isoformat()),
    )
    con.commit()
    row = con.execute("SELECT id FROM monitors WHERE url=?", (url,)).fetchone()
    return int(row["id"])


def list_monitors(con, active_only: bool = True) -> List[Dict]:
    q = "SELECT * FROM monitors" + (" WHERE active=1" if active_only else "") + " ORDER BY id"
    return [dict(r) for r in con.execute(q).fetchall()]


def remove(con, monitor_id: int) -> None:
    con.execute("DELETE FROM checks WHERE monitor_id=?", (monitor_id,))
    con.execute("DELETE FROM monitors WHERE id=?", (monitor_id,))
    con.commit()


def last_hash(con, monitor_id: int) -> str:
    row = con.execute("SELECT hash FROM checks WHERE monitor_id=? ORDER BY id DESC LIMIT 1",
                      (monitor_id,)).fetchone()
    return row["hash"] if row and row["hash"] else ""


def record(con, monitor_id: int, result) -> None:
    con.execute(
        "INSERT INTO checks(monitor_id,ts,ok,status,ms,ssl_days,error,hash,changed) VALUES(?,?,?,?,?,?,?,?,?)",
        (monitor_id, result.checked_at, 1 if result.ok else 0, result.status, result.ms,
         result.ssl_days, result.error, result.content_hash, 1 if result.changed else 0),
    )
    con.commit()


def latest(con, monitor_id: int) -> Optional[Dict]:
    row = con.execute("SELECT * FROM checks WHERE monitor_id=? ORDER BY id DESC LIMIT 1",
                      (monitor_id,)).fetchone()
    return dict(row) if row else None


def history(con, monitor_id: int, days: int = 30, limit: int = 500) -> List[Dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    rows = con.execute(
        "SELECT * FROM checks WHERE monitor_id=? AND ts>=? ORDER BY id ASC LIMIT ?",
        (monitor_id, since, limit),
    ).fetchall()
    return [dict(r) for r in rows]


def uptime(con, monitor_id: int, days: int = 30) -> Dict:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    row = con.execute(
        "SELECT COUNT(*) total, COALESCE(SUM(ok),0) ok, COALESCE(AVG(ms),0) avg_ms "
        "FROM checks WHERE monitor_id=? AND ts>=?",
        (monitor_id, since),
    ).fetchone()
    total = int(row["total"] or 0)
    ok = int(row["ok"] or 0)
    return {
        "total": total,
        "ok": ok,
        "pct": round(100.0 * ok / total, 2) if total else None,
        "avg_ms": int(row["avg_ms"] or 0),
    }


def failures(con, monitor_id: int, days: int = 30, limit: int = 20) -> List[Dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    rows = con.execute(
        "SELECT * FROM checks WHERE monitor_id=? AND ts>=? AND ok=0 ORDER BY id DESC LIMIT ?",
        (monitor_id, since, limit),
    ).fetchall()
    return [dict(r) for r in rows]


def changes(con, monitor_id: int, days: int = 30, limit: int = 10) -> List[Dict]:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    rows = con.execute(
        "SELECT * FROM checks WHERE monitor_id=? AND ts>=? AND changed=1 ORDER BY id DESC LIMIT ?",
        (monitor_id, since, limit),
    ).fetchall()
    return [dict(r) for r in rows]
