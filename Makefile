# Implantic root Makefile.
# Per-package toolchains live under each folder; this file is a thin
# fan-out so CI and contributors have one entry point.
#
# Local-POC stack ports (override with IMPLANTIC_API_PORT / IMPLANTIC_WEB_PORT):
#   * backend  uvicorn   :8092
#   * frontend vite      :8093 (proxies /api -> backend)

IMPLANTIC_API_PORT  ?= 8092
IMPLANTIC_WEB_PORT  ?= 8093
ROOT := $(shell pwd)
BE_ENV := IMPLANTIC_DATABASE_URL=sqlite:///$(ROOT)/backend/poc.db \
          PYTHONPATH=$(ROOT)/ml

.PHONY: help lint typecheck test fmt fixtures contract clean \
        be.install be.lint be.typecheck be.test be.seed be.run \
        fe.install fe.lint fe.typecheck fe.test fe.run \
        ml.install ml.lint ml.test ml.fixtures \
        up down logs e2e

help:
	@echo "Implantic — common targets"
	@echo ""
	@echo "  make up          install + seed + boot backend + frontend (POC ports)"
	@echo "  make down        stop backend + frontend"
	@echo "  make logs        tail backend + frontend logs"
	@echo ""
	@echo "  make lint        run lint across backend + frontend + ml"
	@echo "  make typecheck   run typecheck across backend + frontend"
	@echo "  make test        run unit tests across backend + frontend + ml"
	@echo "  make e2e         run Playwright end-to-end on the running stack"
	@echo "  make fmt         apply formatters in place"
	@echo "  make fixtures    regenerate synthetic fixtures (T1.2)"
	@echo "  make contract    regenerate Pydantic + TS types from openapi.yaml (T0.3)"
	@echo ""
	@echo "  Ports: backend $(IMPLANTIC_API_PORT) / frontend $(IMPLANTIC_WEB_PORT)"

# ---------- aggregate targets ----------

lint:      be.lint fe.lint ml.lint
typecheck: be.typecheck fe.typecheck
test:      be.test fe.test ml.test

fmt:
	$(MAKE) -C backend fmt
	$(MAKE) -C frontend fmt
	$(MAKE) -C ml fmt

fixtures:
	$(MAKE) -C ml fixtures

contract:
	./scripts/generate-contract.sh

# ---------- per-package fan-out ----------

be.install:    ; $(MAKE) -C backend install
be.lint:       ; $(MAKE) -C backend lint
be.typecheck:  ; $(MAKE) -C backend typecheck
be.test:       ; $(MAKE) -C backend test
be.seed:       ; $(MAKE) -C backend seed

fe.install:    ; $(MAKE) -C frontend install
fe.lint:       ; $(MAKE) -C frontend lint
fe.typecheck:  ; $(MAKE) -C frontend typecheck
fe.test:       ; $(MAKE) -C frontend test

ml.install:    ; $(MAKE) -C ml install
ml.lint:       ; $(MAKE) -C ml lint
ml.test:       ; $(MAKE) -C ml test
ml.fixtures:   ; $(MAKE) -C ml fixtures

# ---------- one-shot local POC orchestration ----------

up:
	@bash scripts/up.sh

down:
	@bash scripts/down.sh

logs:
	@echo "=== backend (/tmp/poc-backend.log) ===" && tail -n 40 /tmp/poc-backend.log 2>/dev/null || echo "(no backend log)"
	@echo "" && echo "=== frontend (/tmp/poc-frontend.log) ===" && tail -n 40 /tmp/poc-frontend.log 2>/dev/null || echo "(no frontend log)"

e2e:
	$(MAKE) -C frontend e2e

clean:
	rm -rf frontend/dist frontend/node_modules backend/.pytest_cache backend/.ruff_cache \
	       ml/.pytest_cache ml/.ruff_cache ml/fixtures/out backend/poc.db backend/poc-mcp.db \
	       frontend/playwright-report frontend/test-results
