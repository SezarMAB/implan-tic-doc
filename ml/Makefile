PY ?= python3
VENV ?= .venv
BIN := $(VENV)/bin

.PHONY: install lint typecheck test fmt fixtures

$(BIN)/activate:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install -U pip wheel
	$(BIN)/pip install -e ".[dev]"

install: $(BIN)/activate

lint:
	$(BIN)/ruff check fixtures tests

test:
	$(BIN)/pytest

fmt:
	$(BIN)/ruff format fixtures tests
	$(BIN)/ruff check --fix fixtures tests

fixtures:
	$(BIN)/python -m fixtures.generate

train-fixtures: ## sanity-check the Phase 3 loop on synthetic fixtures only
	@echo "[T3.x] runs against ml/fixtures/out — not real data."
