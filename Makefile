PYTHON := .venv/bin/python
UV := uv

.PHONY: setup verify-sources verify

setup:
	$(UV) sync --frozen

verify-sources:
	$(PYTHON) tools/check_sources.py

verify: verify-sources
