.PHONY: test lint status test-index check-halo up down

PYTHON ?= python3

test:
	$(PYTHON) -m pytest

lint:
	$(PYTHON) -m ruff check farm_twin tests tools
	$(PYTHON) -m mypy farm_twin/halo tests/halo tests/test_golden_pv.py tests/test_migrations.py tests/test_test_index_freshness.py

status:
	$(PYTHON) tools/gen_status.py
	head -n 30 docs/STATUS.md

test-index:
	$(PYTHON) tools/gen_test_index.py --check

check-halo:
	$(PYTHON) tools/check_halo_docstrings.py

up:
	docker compose up -d postgis

down:
	docker compose down
