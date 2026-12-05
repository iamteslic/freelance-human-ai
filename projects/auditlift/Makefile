.PHONY: help audit serve test samples release clean-check

help:
	@echo "make audit URL=https://example.com   # audit one site"
	@echo "make serve                           # local web app on :8080"
	@echo "make leads CITY='Krakow, Poland'     # lead finder"
	@echo "make test                            # run test suite"
	@echo "make samples                         # regenerate the three sample reports"
	@echo "make release                         # build a distributable zip"

audit:
	@test -n "$(URL)" || (echo "URL is required"; exit 1)
	python3 -m auditlift audit "$(URL)" --pages 15 --brand brand.json

serve:
	python3 -m auditlift serve --host 0.0.0.0 --port 8080 --out reports --brand brand.json

leads:
	@test -n "$(CITY)" || (echo "CITY is required"; exit 1)
	python3 -m auditlift leads "$(CITY)" --category "$${CATEGORY:-dentist}" --limit 60 --enrich 20

test:
	python3 tests/run_tests.py

samples:
	python3 -m auditlift audit https://www.python.org --pages 10 --out samples --company "Sample: Python.org" --brand brand.json
	python3 -m auditlift audit https://www.dentalking.pl --pages 12 --out samples --company "Sample: local dental clinic" --brand brand.json
	python3 -m auditlift audit https://example.com --pages 1 --out samples --company "Sample: minimal site" --brand brand.json

release:
	@mkdir -p dist
	@zip -qr "dist/auditlift-$$(date +%Y%m%d).zip" . \
	  -x "reports/*" "leads/*" ".cache/*" "*/__pycache__/*" "*/__pycache__" \
	     "bin/cloudflared" "dist/*" "*.pyc"
	@echo "Release written to dist/"
