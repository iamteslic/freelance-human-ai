#!/usr/bin/env python3
"""Ищет в отслеживаемых файлах абсолютные пути, реальные контакты и артефакты."""
from __future__ import annotations
import re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
tracked = subprocess.check_output(['git', 'ls-files'], text=True).splitlines()
issues = []

# 1. Absolute device paths
for rel in tracked:
    if rel == 'scripts/check-sensitive.py':
        continue
    if rel.endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif', '.pdf')):
        continue
    p = ROOT / rel
    if not p.exists():
        continue
    try:
        text = p.read_text(encoding='utf-8', errors='ignore')
    except Exception:
        continue
    for m in re.finditer(r'(/home/[^\s`"\']+|/Users/[^\s`"\']+|[A-Z]:\\\\[^\s`"\']+)', text):
        if m.group(1).startswith('/home/%i'):
            continue
        issues.append((rel, 'absolute path', m.group(1)[:80]))
    for m in re.finditer(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text):
        email = m.group(0)
        low = email.lower()
        allowed = (
            low.endswith('.example') or low.endswith('example.com') or low.endswith('example.org')
            or low.endswith('example.net') or low == 'git@github.com'
        )
        if not allowed:
            issues.append((rel, 'email', email))
    for m in re.finditer(r'\+[0-9][0-9 ()-]{7,}', text):
        phone = m.group(0).strip()
        digits = re.sub(r'\D', '', phone)
        if set(digits) != {'0'}:
            issues.append((rel, 'phone', phone))

# 2. Sensitive paths/artifacts
for rel in tracked:
    parts = rel.split('/')
    base = parts[-1]
    if 'samples' in parts or 'prospects-demo' in rel:
        issues.append((rel, 'sample path', rel))
    if base.startswith('summary') and base.endswith('.json'):
        issues.append((rel, 'raw research', rel))
    if any(x in parts for x in ('bin', 'dist', '__pycache__', '.cache')):
        issues.append((rel, 'build artifact', rel))
    if base.endswith(('.pyc', '.pyo', '.db', '.sqlite', '.log')):
        issues.append((rel, 'generated file', rel))

# 3. Known real domains / PII markers
markers = ['dentalking.pl', 'nieboli.pl', 'dakadent.pl', 'klinikasliczna.pl',
           'stomatologia-krakow.pl', 'northline.studio', 'python.org', 'GOV.UK',
           'Kraków', 'Krakow', 'client.com']
for rel in tracked:
    if rel == 'scripts/check-sensitive.py':
        continue
    if rel.endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif', '.pdf')):
        continue
    p = ROOT / rel
    if not p.exists():
        continue
    text = p.read_text(encoding='utf-8', errors='ignore')
    for marker in markers:
        if marker in text:
            issues.append((rel, 'real marker', marker))

# 4. Secrets
for rel in tracked:
    if rel == 'scripts/check-sensitive.py':
        continue
    if rel.endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif', '.pdf')):
        continue
    p = ROOT / rel
    if not p.exists():
        continue
    text = p.read_text(encoding='utf-8', errors='ignore')
    for pat in ('BEGIN RSA PRIVATE KEY', 'BEGIN OPENSSH PRIVATE KEY'):
        if pat in text:
            issues.append((rel, 'secret', pat))

# Deduplicate
seen = set()
for item in issues:
    if item not in seen:
        seen.add(item)
        print(f'ISSUE {item[0]} :: {item[1]} :: {item[2]}')
print(f'checked {len(tracked)} tracked files, issues: {len(seen)}')
sys.exit(1 if seen else 0)
