# `frontend/` — React + TypeScript + Vite + Tailwind

Single-page app for the research-only implant recognition flow. Types are
**generated from `shared/contract/openapi.yaml`** (do not hand-edit).

## Quickstart

```bash
make install
make lint
make typecheck
make test
make dev     # vite dev server
```

## Layout

```
frontend/
├── src/
│   ├── main.tsx               # entry
│   ├── App.tsx                # routes + ResearchOnlyBanner
│   ├── api/                   # generated client + zod schemas
│   ├── contract/generated/    # ts types + zod (regenerated from openapi.yaml)
│   ├── components/            # ResearchOnlyBanner, UnknownState, ...
│   ├── pages/                 # upload, result, history, login
│   ├── workers/               # T2.3 quality-gate worker
│   └── lib/                   # auth client, queue (T2.5 retry)
└── tests/                     # vitest
```

## Safety invariants

- `ResearchOnlyBanner` is mounted on every route.
- Top-3 + calibrated-confidence + explicit `unknown` state is the only result
  rendering. Never render a confident "answer" for a low-confidence prediction.
- No image bytes ever sent off-origin.
