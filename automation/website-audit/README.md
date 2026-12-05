# website-audit

Технический аудит главной страницы: HTTPS, title, description, H1, canonical, robots, sitemap, schema, alt, security headers, TTFB.

```bash
python3 automation/website-audit/check.py https://example.com out/audit.json
```

Выход: `out/audit.json`, `out/audit.html`.
