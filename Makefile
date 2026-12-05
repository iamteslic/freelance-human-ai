.PHONY: bootstrap smoke check check-links check-sensitive clean

bootstrap:
	bash scripts/bootstrap.sh

smoke:
	bash scripts/smoke-test.sh

check-links:
	python3 scripts/check-links.py

check-sensitive:
	python3 scripts/check-sensitive.py

check: check-links check-sensitive smoke

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete
