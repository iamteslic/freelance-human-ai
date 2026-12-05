# Research data

`summary.json` contains the per-site results of the 20-site field study summarised in
`../RESEARCH.md`. It includes business names and public URLs, so treat it as business data:
do not publish the raw file, only aggregates.

Regenerate the report:

```bash
python3 scripts/research_report.py research/summary.json RESEARCH.md
```

Legal notes:

- Business locations and contact data come from OpenStreetMap, © OpenStreetMap contributors,
  licensed under ODbL 1.0. Attribution is required if the data is redistributed.
- Only public website pages were fetched. No private data, logins or personal information.
- The sample is a convenience sample, not a representative market study. Label it as such.
