PYTHON := .venv/bin/python
UV := uv

.PHONY: setup build build-regular build-web verify verify-sources verify-policy verify-regular verify-web release

setup:
	$(UV) sync --frozen

verify-sources:
	$(PYTHON) tools/check_sources.py

verify-policy:
	$(PYTHON) tools/verify_width_policy.py
	$(PYTHON) tools/verify_glyph_ownership.py

build-regular:
	$(PYTHON) tools/build_regular.py

build-web: build-regular
	$(PYTHON) tools/build_web.py

build: build-web

verify-regular:
	$(PYTHON) tools/verify_regular.py

verify-web:
	$(PYTHON) tools/verify_web.py

verify: verify-sources verify-policy verify-regular verify-web

release: build verify
	$(PYTHON) tools/package_release.py
