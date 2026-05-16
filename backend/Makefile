PY ?= python3
PIP ?= $(PY) -m pip
VENV ?= .venv
BIN := $(VENV)/bin

.PHONY: install lint typecheck test fmt dev seed migrate

$(BIN)/activate:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install -U pip wheel
	$(BIN)/pip install -e ".[dev]"

install: $(BIN)/activate

lint:
	$(BIN)/ruff check app tests

typecheck:
	$(BIN)/mypy app

test:
	$(BIN)/pytest

fmt:
	$(BIN)/ruff format app tests
	$(BIN)/ruff check --fix app tests

migrate:
	$(BIN)/alembic upgrade head

seed: migrate
	$(BIN)/python -m app.db.seed

dev:
	$(BIN)/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
