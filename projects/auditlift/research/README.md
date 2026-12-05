# Research data

The raw per-site results have been removed from the public repository because they contain
business names and public URLs. The aggregate article is in `../RESEARCH.md`.

Regenerate the report:

```bash
python3 scripts/research_report.py research/summary.json RESEARCH.md
```

Legal notes:

- Business locations and contact data come from OpenStreetMap, © OpenStreetMap contributors,
  licensed under ODbL 1.0. Attribution is required if the data is redistributed.
- Only public website pages were fetched. No private data, logins or personal information.
- The sample is a convenience sample, not a representative market study. Label it as such.
