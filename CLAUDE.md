# Working on Footnote

Read [ARCHITECTURE.md](ARCHITECTURE.md), [docs/ROADMAP.md](docs/ROADMAP.md) and
[docs/enterprise/PLAN.md](docs/enterprise/PLAN.md) first.

- **Current program: the enterprise modules M0–M13**
  ([ADR-013](docs/adr/ADR-013-enterprise-program.md)).
  - Work one module at a time, in the plan's order, on its `E<module>-NN` tasks.
  - A module is done only when the owner ticks `docs/enterprise/signoff/M<n>.md`.
    Write that file, then stop. Never start the next module, or call one done,
    before the tick. After the tick, a line goes into `eval/RESULTS.md`.
- **Current phase for claims: 0** (ground truth, ICP validation, normalization
  spec).
  - Phase gates now govern *claims*, not code. No accuracy figure, tie-out rate or
    Track A rate is shown to customers or published before P4-13 (and, for Track A,
    its own gate).
  - Nothing is called "validated" or "phase complete" before its gate is met and
    recorded in `eval/RESULTS.md`.
  - Pricing and selling claims follow the Phase 4 and 5 gates.
- **Track A** (evaluated agent,
  [ADR-011](docs/adr/ADR-011-agent-numbers-by-reference.md),
  [docs/agent/PLAN.md](docs/agent/PLAN.md)) continues as module M9 and changes no
  phase gate.

## Commands

- `make check`: lint, format check, mypy strict, tests. Must pass before you
  commit. Without `make` (e.g. Windows), run `ruff check backend`,
  `ruff format --check backend`, `mypy`, and `cd backend && pytest`.
- `make security` (bandit, in `make check`) and `make audit` (pip-audit, needs
  network) are the static security checks from E0-05. Without `make`, run
  `python -m bandit -q -c bandit.yaml -r backend/app backend/tools`. Mark a
  reviewed bandit false positive inline with `# nosec <ID>` and a reason. Add a
  pip-audit ignore only with a reason in `ci.yml` and a test that keeps it true.
- `cd backend && pytest path/to/test.py`: run a single test file.
- Imports are rooted at `backend/` (`from app.extraction.models import ...`).

## Rules

- Gates, not dates. Atomic tickets: ≤1 day, one concern, one PR, with tests.
- Public filing data is global (keyed by CIK + accession + period); customer data
  is tenant-scoped. Reported values are append-only observations, never overwritten.
- An LLM may at most *suggest labels* for human confirmation, and only where the
  roadmap allows it (P3-08). Exception: as an independent second reader of gold-set
  filings (P0-05b). That output is evaluation data, never served, and every gold
  label records `verified_by` (`tieout` / `model_agreement` / `human`).
- Served numbers come only from deterministic code. Never let an LLM produce or alter
  a served numeric value (the P0-05b gold-set reading above is evaluation data only).
  The Track A agent cites values by ID only; a deterministic renderer writes the
  number and a provenance gate rejects any numeral the model typed (ADR-011).
- No silent failure. Return an explicit status or reason; never swallow an
  exception or default a value to keep things green (e.g. no `except: pass`, no
  guessed scale).
- Every extracted value keeps its as-reported string and a `Locator`.
- Never fabricate data: no invented SEC URLs, CIKs, contact emails, or labels.
  Test fixtures must be clearly fixtures. Gold labels need labeler, date, and
  source URL.
- Do not call a feature done until it has run on a real saved SEC filing and a
  human has checked the output.
- Keep the boundaries in `backend/tests/test_architecture_boundaries.py`:
  - Only `ingestion/edgar/` touches the network. The one exception is model API
    calls from `app/agent/llm.py` and `tools/agent_eval/` (ADR-011).
  - App code reaches tenant tables (`TENANT_TABLES` in `app/store/tenant.py`) only
    through `app/store/tenant.py`, which always sets the org context (ADR-013).
    No other module writes SQL against a tenant table.
  - `web/` and `excel/` never compute a served number. They render API values and
    show each value's `obs_id`. This enters the boundary test when the package
    first exists (E3-01, E8-01).
  - A new boundary rule enters the test with the task that introduces it, and the
    test is written to fail first.
- `[YOU]` tasks (accounts, legal, interviews, second labeller) belong to the
  owner. Prepare them, for example with a runbook, and stop. Never create
  accounts or accept terms on the owner's behalf.
- Typing is `mypy --strict`; fix types rather than adding `# type: ignore`.
- Tests live in `backend/tests/<package>/`, grouped by the package they cover.
- Record irreversible decisions in [DECISIONS.md](DECISIONS.md).
- The removed PDF/workbook product lives at git tag `v0-extraction`. Consult it
  for reference, but do not restore it wholesale.
