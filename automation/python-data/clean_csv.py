#!/usr/bin/env python3
"""Пилот: очистка CSV, дедупликация и сводка. Без внешних зависимостей."""
from __future__ import annotations
import csv, json, re, sys
from pathlib import Path


def clean(input_path: str, output_path: str | None = None) -> dict:
    src = Path(input_path)
    rows = []
    with src.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = [ (name or "").strip() for name in (reader.fieldnames or []) ]
        for row in reader:
            clean_row = {}
            for k, v in row.items():
                key = (k or "").strip()
                val = (v or "").strip()
                val = re.sub(r"\s+", " ", val)
                clean_row[key] = val
            if any(clean_row.values()):
                rows.append(clean_row)
    # dedupe by full row
    seen = set()
    unique = []
    for row in rows:
        key = tuple(row.get(k, "") for k in fieldnames)
        if key not in seen:
            seen.add(key)
            unique.append(row)
    out = Path(output_path or src.with_name(src.stem + "_clean.csv"))
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(unique)
    summary = {
        "input": str(src),
        "output": str(out),
        "rows_in": len(rows),
        "rows_out": len(unique),
        "duplicates_removed": len(rows) - len(unique),
        "columns": fieldnames,
    }
    return summary


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python clean_csv.py input.csv [output.csv]")
        raise SystemExit(1)
    result = clean(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
