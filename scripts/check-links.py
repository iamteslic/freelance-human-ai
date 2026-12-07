#!/usr/bin/env python3
"""Проверка относительных ссылок в markdown. Запускать из корня репозитория."""
from __future__ import annotations
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
files = subprocess.check_output(['git', 'ls-files', '*.md'], text=True).splitlines()
bad = []
for rel in files:
    if rel.startswith('templates/'):
        continue
    p = ROOT / rel
    if not p.exists():
        continue
    text = p.read_text(encoding='utf-8', errors='ignore')
    for m in re.finditer(r'\]\(([^)]+)\)', text):
        target = m.group(1).strip()
        if not target or target.startswith(('http://', 'https://', '#', 'mailto:', 'tel:')):
            continue
        if '{' in target or '<' in target or target.startswith('..') and '{' in target:
            continue
        target = target.split('#')[0].strip()
        if not target:
            continue
        q = (p.parent / target).resolve()
        if not q.exists():
            bad.append((rel, target))
for rel, target in bad:
    print(f'BROKEN {rel} -> {target}')
print(f'checked {len(files)} markdown files, broken links: {len(bad)}')
sys.exit(1 if bad else 0)
