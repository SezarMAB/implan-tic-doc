# Implantic root Makefile.
# Each per-package toolchain lives inside its folder; this file is a thin
# fan-out so CI and contributors have one entry point.

.PHONY: help lint typecheck test fmt fixtures contract clean \
        be.install be.lint be.typecheck be.test \
        fe.install fe.lint fe.typecheck fe.test \
        ml.install ml.lint ml.test \
        dev down

help:
	@echo "Implantic — common targets"
	@echo ""
	@echo "  make lint        run lint across backend + frontend + ml"
	@echo "  make typecheck   run typecheck across backend + frontend"
	@echo "  make test        run unit tests across backend + frontend + ml"
	@echo "  make fmt         apply formatters in place"
	@echo "  make fixtures    regenerate synthetic fixtures (T1.2)"
	@echo "  make contract    regenerate Pydantic + TS types from openapi.yaml (T0.3)"
	@echo "  make dev         docker-compose up the local stack"
	@echo "  make down        docker-compose down"
	@echo ""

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
	$(MAKE) -C shared/contract generate

# ---------- per-package fan-out ----------

be.install:    ; $(MAKE) -C backend install
be.lint:       ; $(MAKE) -C backend lint
be.typecheck:  ; $(MAKE) -C backend typecheck
be.test:       ; $(MAKE) -C backend test

fe.install:    ; $(MAKE) -C frontend install
fe.lint:       ; $(MAKE) -C frontend lint
fe.typecheck:  ; $(MAKE) -C frontend typecheck
fe.test:       ; $(MAKE) -C frontend test

ml.install:    ; $(MAKE) -C ml install
ml.lint:       ; $(MAKE) -C ml lint
ml.test:       ; $(MAKE) -C ml test

# ---------- docker-compose dev stack ----------

dev:
	cd infra && docker compose up --build

down:
	cd infra && docker compose down -v

clean:
	rm -rf frontend/dist frontend/node_modules backend/.pytest_cache backend/.ruff_cache \
	       ml/.pytest_cache ml/.ruff_cache ml/fixtures/out
