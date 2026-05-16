<!-- Implantic PR template -->

## Task ID

> Reference the task you are closing, e.g. `T1.5`.

- Task ID: `T_._`
- Tag: `[A]` / `[A+R]` / `[H]`
- Acceptance criteria (paste verbatim from the task plan):
  -
  -

## Summary

<one or two sentences — what changed and why>

## Tests proving each acceptance criterion

- [ ] Acceptance criterion 1 → test path + name
- [ ] Acceptance criterion 2 → test path + name

## Contract impact

- [ ] No change to `shared/contract/openapi.yaml`.
- [ ] If you needed a contract change: **STOP** and open a discussion issue first.

## Safety invariants checklist

- [ ] No LLM / generative text introduced anywhere in the pipeline.
- [ ] Every new user-facing screen carries the research-only banner.
- [ ] No low-confidence guess is presented as a definitive answer.
- [ ] No PII written; ingestion strips metadata; only content-hash stored.
- [ ] No patient/research data leaves the app's own backend.
