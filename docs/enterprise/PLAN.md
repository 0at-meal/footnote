# Footnote Enterprise Program: from demo to enterprise web app

> **Status:** approved by the owner 2026-12-13 ([ADR-013](../adr/ADR-013-enterprise-program.md)).
> This is the standing plan for the enterprise program. Changes to it go in
> [DECISIONS.md](../../DECISIONS.md). Phase gates in [ROADMAP.md](../ROADMAP.md) §7 still govern
> *claims*; this plan governs the order of *code*.

## Module status

A module is **done** only when the owner has ticked its sign-off file and a line is in
`eval/RESULTS.md`. "Awaiting sign-off" means the agent has finished and stopped.

| Module | Scope | Status | Sign-off |
|---|---|---|---|
| M0 | Governance and program setup | Done (signed off 2026-12-13) | [M0.md](signoff/M0.md) |
| M1 | Platform core (Postgres, R2, deploy, observability) | Not started | |
| M2 | Identity, tenancy, RBAC, audit | Not started | |
| M3 | Terminal web app v2 | Not started | |
| M4 | Universe scale | Not started | |
| M5 | Engine coverage and new metrics | Not started | |
| M6 | Verification ops and point-in-time trust | Not started | |
| M7 | Policy profiles and persona workspaces | Not started | |
| M8 | Excel add-in | Not started | |
| M9 | Trusted AI analyst (Track A completion) | Not started | |
| M10 | Credit agreements and covenant EBITDA | Not started | |
| M11 | Network-effect corrections | Not started | |
| M12 | Guidance and transcripts | Not started | |
| M13 | Security and compliance posture | Not started | |

**Research motto: "Provable, not plausible."** Footnote becomes the system of record for how every
US issuer adjusts its earnings. Every number is traceable to sec.gov, every change is surfaced,
and each firm's policy is encoded once.

## Context

Footnote today is a working local demo: EDGAR ingest for 50 issuers over 8 quarters, a deterministic
bridge engine with sum and XBRL tie-outs, an append-only SQLite store (`backend/app/store/schema.sql`),
analytics (recasts, definition changes, normalization preview), a FastAPI read API with no auth
(`backend/app/api/main.py`, 151 lines), a 1,117-line single-file web app (`web/index.html`), Excel
export, and Track A (agent with numbers by reference, MCP server, credit brief). There are no
tenants, no hosting, no customer workflow, no Excel add-in, and coverage is 50 issuers.
Until ADR-013, CLAUDE.md blocked anything past Phase 0.

The owner's decisions from the 9-question interview (2026-12-13):

| Topic | Decision |
|---|---|
| Buyer | Both credit/lev-fin **and** equity/forensic, with workspaces per persona |
| Gates | Override with **ADR-013**. Phase gates now govern *claims* (accuracy, "validated", pricing) and stop governing *code* |
| Infra | $0 free tiers now, built so that moving to paid tiers is config, not a rewrite |
| Data | Full US universe, more metrics and documents (incl. credit agreements), guidance and transcripts |
| Moat | All four: point-in-time verified history, policy-profile lock-in, network-effect corrections, a trusted AI analyst |
| Surfaces | Terminal-grade web app and an Excel add-in |
| AI | Hard line kept: no LLM ever produces or alters a served number |
| Enterprise | Auth/orgs/RBAC/SSO, audit log and lineage, security and compliance posture (billing deferred) |
| Done rule | The agent builds, tests and runs it on real filings, then writes a sign-off checklist. A module is done only when the owner ticks it |

## Research findings that shape the plan

1. **The trust gap is the moat.** Daloopa's own benchmark puts frontier models at 89–91% numeric
   accuracy *with* structured MCP data, and calls that "not enough" for production finance work
   ([Daloopa](https://daloopa.com/blog/research/benchmarking-ai-agents-on-financial-retrieval)).
   Hebbia, Rogo and AlphaSense compete on citations, not number guarantees. Footnote's ADR-011
   design (numbers by ID, provenance gate) gives a structural 0% typed-number guarantee. Lead with
   that, but **publish no rate before P4-13 and the Track A gate**.
2. **Covenant EBITDA is the credit buyer's real pain.** Add-back caps (often ≥20–25% of EBITDA),
   cost-savings and synergy add-backs vary by deal
   ([Davis Polk](https://www.davispolk.com/financial-covenants/ebitda-addbacks-bsl-financings-run-rate-cost-savings-synergies-and-caps),
   [Thomson Reuters](https://legal.thomsonreuters.com/blog/cost-savings-ebitda-addbacks/)).
   Public credit agreements sit on EDGAR as EX-10 exhibits
   ([example](https://sec.gov/Archives/edgar/data/1559865/000155986526000033/evertec-exhibit101.htm)).
   Comparing reported Adjusted EBITDA against the credit agreement's definition is something
   neither Daloopa nor terminals offer. Octus and 9fin cover covenants as legal analysis, not tied to
   reported bridges.
3. **Transcripts are a licensing risk.** Free and legal transcripts exist only where the issuer files
   them on EDGAR (EX-99.2 under Item 7.01, which is uncommon). Vendor transcripts are licensed.
   → Guidance comes from filed outlook tables first. Licensed transcripts sit behind an ADR and a
   cost gate.
4. **Full universe is feasible on $0.** Nightly `submissions.zip` and `companyfacts.zip` bulk files,
   with the live API only for deltas at ≤10 req/s per user total
   ([SEC](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)). EFTS
   full-text search (2001+) can discover credit agreements and non-GAAP comment letters.
5. **Enterprise auth on $0.** WorkOS AuthKit is free to 1M MAU. SSO and SCIM cost about $125 per
   connection, billed only when a customer turns it on, so it is a pass-through cost
   ([WorkOS](https://workos.com/pricing)). This replaces Clerk (P4-02) and is recorded in ADR-013.
6. **Tenancy.** Postgres RLS with a transaction-local `SET LOCAL app.org_id`, plus app-level filters
   as defence in depth, plus cross-tenant leak tests ([Neon](https://neon.com/guides/rls-multi-tenant-apps),
   [AWS](https://docs.aws.amazon.com/prescriptive-guidance/latest/saas-multitenant-managed-postgresql/rls.html)).
7. **Excel add-in.** Office.js custom functions on a **shared runtime** with the **add-in-only XML
   manifest**, because the unified manifest doesn't support custom functions. Firms deploy it
   centrally from the M365 admin centre ([Microsoft Learn](https://learn.microsoft.com/office/dev/add-ins/develop/configure-your-add-in-to-use-a-shared-runtime)).
8. **SOC 2 on $0.** A self-hosted Comp AI or Probo (open source) covers the control docs and evidence.
   The auditor is a paid, owner-only step at pilot time ([Help Net](https://www.helpnetsecurity.com/2026/04/07/comp-ai-open-source-compliance-platform/)).
9. **Terminal UX patterns.** One global ⌘K palette holding every command with its shortcut shown,
   j/k/Enter/Esc everywhere, `?` for the shortcut sheet, 36–40px virtualized grid rows, and WAI-ARIA
   grid keyboard behaviour.
10. **Forensic data on EDGAR.** SEC comment letters (UPLOAD/CORRESP) on non-GAAP measures are
    public. Footnote can link them to the add-back line they challenge.

## Target architecture (kept rules, new layers)

```
EDGAR bulk zips + live deltas ─► ingestion/edgar (only network code, unchanged rule)
  ─► R2 raw store (sha256, write-once) ─► extraction (bridges, metrics, guidance, clauses)
  ─► Postgres GLOBAL (append-only observations, as today, ported)   ← SQLite stays for local/dev/test
  ─► Postgres TENANT (RLS): orgs, members, roles, policies, watchlists, notes, corrections, audit_log, api_keys
  ─► FastAPI (auth middleware → tenant session → routers) ─► Web app (React+TS, Cloudflare Pages)
                                                         ─► Excel add-in (Office.js, same API)
                                                         ─► MCP server (existing, now OAuth)
```

Unchanged invariants: deterministic numbers; LLM imports only in `agent/llm.py` and
`tools/agent_eval/`; `analytics/api/export` never import `ingestion/pipeline`; every value keeps
`value_raw` and a Locator; no silent failure; append-only observations. New boundary rules: `api/`
reaches tenant tables only through `store/tenant.py`, which always sets the org context. `web/`
and `excel/` never compute a number; they render API values and show their `obs_id`.

Stack choices: psycopg 3 + raw SQL with numbered migrations (matching today's raw-SQL `Store`,
which avoids an ORM rewrite). WorkOS for auth. React + TypeScript + Vite + TanStack Table/Virtual +
cmdk for the web app. Office.js for Excel. Sentry free tier and structured JSON logs. GitHub
Actions cron for jobs. Cloud Run, Neon, R2 and Cloudflare Pages for hosting. (C: has ~6 GB free, so
node work follows ADR-012's off-drive dependency pattern if space runs short.)

## How modules run

- One module per `/goal`, in the order below. A task is ≤1 day, covers one concern, lands as one PR
  with tests, and passes `make check` (or the Windows equivalent). A web or Excel task also needs a
  green `npm test` and typecheck.
- **Close-out for every module:** all tasks merged; a run on real saved SEC filings where relevant;
  `docs/enterprise/signoff/M<n>.md` lists what to click and check, including at least 3 sec.gov
  spot checks; the owner ticks it, then a line goes into `eval/RESULTS.md`. Nothing is called done
  before the tick.
- `[YOU]` marks owner-only steps (accounts, legal, interviews, second labeller). The agent prepares
  each one and stops there.

---

## Modules and atomic tasks

### M0: Governance and program setup
- E0-01 ADR-013 "Enterprise program": gates govern claims only, the module order, WorkOS instead of Clerk, React web app. Add a DECISIONS entry.
- E0-02 Update CLAUDE.md: the current program is enterprise modules; keep every hard rule; add the new boundary rules.
- E0-03 `docs/enterprise/PLAN.md`: this plan, the task list and the sign-off template. Link it from ROADMAP §7.
- E0-04 Extend `test_architecture_boundaries.py` with the tenant-access rule (failing test first, then a stub `store/tenant.py`).
- E0-05 CI: add `pip-audit`, `bandit`, and later the web and Excel jobs (placeholders that pass while empty).

### M1: Platform core (Postgres, R2, deploy, observability)
- E1-01 Store interface: extract a `Store` protocol from `store/db.py`. The SQLite implementation passes the existing tests unchanged.
- E1-02 Port the schema to Postgres-compatible SQL plus a `migrations/NNNN_*.sql` runner (both dialects) and a `schema_version` check.
- E1-03 `PostgresStore` (psycopg 3). Run the full store test suite against both backends (Postgres via a CI service container).
- E1-04 Migration tool: copy the SQLite store to Postgres, with row counts and checksums asserted equal.
- E1-05 Raw document store abstraction (local dir now, R2 adapter). Write-once, sha256-keyed, used by ingest.
- E1-06 Config: 12-factor settings (`DATABASE_URL`, `RAW_STORE`, `ENV`) and refusal to start with missing secrets (no defaults).
- E1-07 Structured JSON logging, request IDs, and a Sentry hook (no-op without a DSN; no silent swallowing).
- E1-08 Dockerfile and Cloud Run deploy workflow with health and readiness endpoints; measure cold start → RESULTS.
- E1-09 `[YOU]` Create the Neon, R2, Cloud Run and Cloudflare accounts. The agent supplies a step-by-step runbook.
- E1-10 Ingest job on GitHub Actions cron writing to Neon and R2, with run stats and failures persisted.

### M2: Identity, tenancy, RBAC, audit
- E2-01 Tenant schema: orgs, members, roles (admin/analyst/reviewer/viewer), and RLS policies keyed on `app.org_id`.
- E2-02 `store/tenant.py`: a transaction-scoped tenant session (`SET LOCAL`). The cross-tenant read and write tests must fail closed.
- E2-03 WorkOS AuthKit login: session cookie, JWT verification middleware, and a `/api/me` endpoint.
- E2-04 RBAC dependency for FastAPI routes, with a permission matrix test for every route.
- E2-05 Org admin API: invite, change role, remove member. Each action audited.
- E2-06 Append-only `audit_log` (actor, org, action, target, ip, ua, at) on views, exports, policy changes and role changes. No update or delete grants.
- E2-07 API keys: hashed at rest, scoped, revocable, with per-key rate limiting.
- E2-08 SSO/SCIM via WorkOS org connections (config-gated, off by default) and a directory-sync deprovision test.
- E2-09 Global data stays global: tests prove public tables carry no org_id and tenant tables carry no public values.

### M3: Terminal web app v2 (usability)
- E3-01 Scaffold `web/` with React, TS, Vite, a typed API client generated from OpenAPI, and the design tokens and fonts from today's app.
- E3-02 App shell: auth gate, org switcher, left rail, split panes, URL state, and `?` shortcut sheet.
- E3-03 ⌘K command palette: issuers, views and actions, with recents and shortcut hints. Fuzzy search runs on the server.
- E3-04 Virtualized issuer grid: keyboard navigation, column picker, saved views (tenant table).
- E3-05 Issuer page: bridge history matrix, as-first-reported vs current toggle, recast markers.
- E3-06 Source viewer: click any number to see the sec.gov exhibit with the cell highlighted (reuse `analytics/source.py`).
- E3-07 Changes inbox (definition changes, recasts, recurring "non-recurring" items) with triage states per user.
- E3-08 Compare view: peer add-back mix, reported vs normalized, with the reused waterfall.
- E3-09 Watchlists and notes (tenant), plus the weekly digest email (reuse `analytics/digest.py`).
- E3-10 Lineage panel: every number shows obs_id → bridge → filing sha256 → run → engine version → policy version.
- E3-11 Playwright e2e for the core keyboard flows, an a11y (axe) check, and a performance budget (grid with 5K rows at 60fps).
- E3-12 Retire `web/index.html` behind a flag. The static demo export keeps working.

### M4: Universe scale (full US coverage)
- E4-01 Nightly bulk `submissions.zip` ingest builds the full filer universe (CIK, tickers, SIC, FYE).
- E4-02 `filings.files` paging (P1-04) for deep history.
- E4-03 Discover Item 2.02 8-Ks with EX-99.x across the universe, rate-budgeted and resumable.
- E4-04 Nightly `companyfacts.zip` load for XBRL anchors (replaces per-CIK fetch).
- E4-05 Backfill orchestrator: a priority queue (watchlisted issuers first), checkpointing, a resumable cursor, and failures persisted.
- E4-06 Coverage dashboard: issuers × quarters, with status and reason per cell.
- E4-07 Scale test: 1,000 issuers × 8 quarters. Record runtime, Neon CU-hours and storage → RESULTS, plus migration-trigger checks.

### M5: Engine coverage and new metrics
- E5-01 Reverse-laid bridges (EBITDA down to net income, e.g. BYD), with real-filing fixtures.
- E5-02 Tables that interleave amount and margin columns (e.g. USFD).
- E5-03 A metric registry: Adjusted EBITDA, Adjusted Operating Income (AMCX), Adjusted EPS, Adjusted FCF. One bridge per metric per release.
- E5-04 10-Q/10-K non-GAAP reconciliations (MD&A HTML) as a second source, with a cross-source consistency check.
- E5-05 XBRL anchors with dimensional facts and more concepts (D&A, interest, debt) → net leverage inputs.
- E5-06 Deterministic net leverage (reported and normalized EBITDA vs XBRL debt), with the formula trace stored.
- E5-07 Held-out re-evaluation on ≥400 releases. Report table-found rate and tie-out rates with N → RESULTS.

### M6: Verification ops and point-in-time trust (moat 1)
- E6-01 Web review console (reviewer role): new labels, failed tie-outs, keyboard approve/reject, each decision → `label_memory` source=`human`.
- E6-02 Review queue prioritization (watchlisted, high-$ lines first) and a throughput metric.
- E6-03 Point-in-time API: `as_of=<date>` on every read returns what was known then (observations filed ≤ date).
- E6-04 Verification ledger: each observation's verification state (tie-out, human, unverified), shown on every number.
- E6-05 Accuracy page generator (N, label provenance, CI). Hidden until P4-13 is recorded (enforced by test).
- E6-06 `[YOU + second person]` P4-13 second-labeller agreement on 10 gold releases.
- E6-07 SEC comment letters: ingest UPLOAD/CORRESP that mention non-GAAP measures and link them to issuer and line (forensic signal).

### M7: Policy profiles and persona workspaces (moat 2)
- E7-01 Tenant `policies` table: versioned, immutable versions, forked from `footnote-default`. Reuse `analytics/normalize.py` `Policy`.
- E7-02 Policy editor UI: per-category treatment, recurrence window and threshold, a diff between versions, audited.
- E7-03 Apply a policy across the universe or a watchlist (deterministic, cached per policy version).
- E7-04 Credit workspace: reported vs normalized EBITDA, net leverage, add-back share of EBITDA, synergy and cost-savings exposure.
- E7-05 Forensic workspace: GAAP vs non-GAAP gap trend, add-back growth, recurring "non-recurring" items, comment-letter flags.
- E7-06 Screens: universe filters on any deterministic metric (e.g. "add-backs > 25% of Adj. EBITDA, 3 of 4 quarters").
- E7-07 Policy-aware Excel export (extend `export/excel.py`): org policy columns and source comments.

### M8: Excel add-in
- E8-01 Scaffold `excel/`: Office.js, TS, shared runtime, add-in-only XML manifest, sideload docs.
- E8-02 Auth in the add-in (WorkOS via Office dialog API), with token refresh.
- E8-03 Custom functions: `=FN.EBITDA(ticker, period, basis)`, `=FN.LINE(...)`, `=FN.NORM(ticker, period, policy)`, `=FN.LEVERAGE(...)`. Values come only from the API, and errors return explicit `#N/A` reasons.
- E8-04 Batching and caching (one API call per recalc wave), plus an `as_of` argument for point-in-time.
- E8-05 Task pane: select a cell to see the source excerpt, lineage, verification state and an "open on sec.gov" link.
- E8-06 "Insert bridge" command writes a full bridge table with live formulas.
- E8-07 Centralized-deployment guide and manifest validation in CI. `[YOU]` test in a real M365 tenant.

### M9: Trusted AI analyst (moat 4; Track A completion)
- E9-01 A-13: first full eval run, all systems × 3 trials → RESULTS.
- E9-02 to E9-04 A-14..16: fix the top 3 failure classes, one each.
- E9-05 `[YOU]` A-17: human check of 30 answers.
- E9-06 A-20: ask-with-receipts API (tenant-scoped, audited, budget-capped per org).
- E9-07 Ask panel in the web app: every number is a clickable citation into the source viewer, and refusals are shown.
- E9-08 Ask from Excel task pane (answers render cited values, no typed numbers).
- E9-09 MCP server behind OAuth (WorkOS) for firms' own agents. Read-only and audited.
- Gate: Track A exit gate plus P4-13 before any accuracy claim.

### M10: Credit agreements and covenant EBITDA
- E10-01 Discover EX-10 credit agreements and amendments (8-K Item 1.01, 10-Q/10-K exhibits, EFTS "Consolidated EBITDA").
- E10-02 Deterministic section parser: the definitions article finds "Consolidated EBITDA" and its clauses (i), (ii)…, each with a Locator and quote.
- E10-03 Deterministic cap parser: "% of Consolidated EBITDA" caps and look-forward periods, kept as-reported strings plus a parsed Decimal, with `needs_review` when ambiguous.
- E10-04 Covenant parser: maximum leverage and minimum coverage levels and step-downs, deterministic. Unparsed covenants are recorded with a reason.
- E10-05 Amendment chain: link amendments to the base agreement and keep definition versions over time (append-only).
- E10-06 Reviewer flow for clause-to-category mapping (human-confirmed, same taxonomy as add-backs).
- E10-07 "Reported vs covenant definition" view: which reported add-backs the credit agreement permits, caps or excludes (deterministic comparison, flagged where unclear).
- E10-08 Real-filing evaluation on 20 agreements, human-checked → RESULTS.

### M11: Network-effect corrections (moat 3)
- E11-01 Org-level opt-in setting (default off) with ToS hook. `[YOU]` ToS clause (P4-10).
- E11-02 Correction submission on any number or label (tenant row: reason, evidence link, quote).
- E11-03 Verification queue: a Footnote reviewer confirms against sec.gov, then the shared label memory updates (source `human`, provenance `community`, no customer identity).
- E11-04 Anonymization tests: no org, user or note ever leaks into the global tables.
- E11-05 Contributor feedback: the submitter sees the status. Org-level metrics for value received vs given.

### M12: Guidance and transcripts
- E12-01 Deterministic outlook-table extraction from EX-99.1 (guidance ranges: low, high, metric, period), with a Locator.
- E12-02 Guidance-vs-actual tracking and guidance revisions (append-only), shown in the issuer page and the Excel `=FN.GUIDE(...)`.
- E12-03 EDGAR-filed transcripts (EX-99.x under Item 7.01): ingest and store text with Locators, searchable. No numbers extracted by LLM.
- E12-04 "Stated vs filed" check: deterministic matching of numbers in filed transcripts against bridge values, flagged when they differ.
- E12-05 ADR-014 (draft, `[YOU]` decides): licensed transcript feed, covering cost, licence scope and redistribution limits. Nothing is built before it is accepted.

### M13: Security and compliance posture
- E13-01 Security headers and CSP, CORS allowlist, CSRF on cookie routes, input limits. Each has a test.
- E13-02 Secrets management (Cloud Run secrets / GitHub OIDC), with no secrets in the repo (enforced by a gitleaks CI check).
- E13-03 Backups and PITR runbook (Neon), with a restore drill recorded.
- E13-04 Threat model (STRIDE), data-flow diagram and data classification (public vs tenant).
- E13-05 SOC 2-ready control set: policies, an evidence map to CI artefacts, optionally a self-hosted Comp AI.
- E13-06 Incident response runbook, status page, and an SLA/SLO draft from measured uptime.
- E13-07 `[YOU]` DPA, privacy policy, ToS, a pen-test vendor and an auditor when a pilot needs them.
- E13-08 Data-retention and deletion flows for tenant data (org offboarding), audited.

### Module order
M0 → M1 → M2 → M3 → M4 → M5 → M6 → M7 → M8 → M9 → M10 → M11 → M12 → M13.
M13's baseline items (headers, secrets, gitleaks) start in M1 and M2; M13 formalises them before
any paid pilot. The data modules (M4 and M5) follow the web app so that the new data is usable
the moment it exists.

## Critical files
- New: `docs/adr/ADR-013-enterprise-program.md`, `docs/enterprise/PLAN.md`, `docs/enterprise/signoff/`,
  `backend/migrations/`, `backend/app/store/{protocol,postgres,tenant}.py`, `backend/app/auth/`,
  `backend/app/api/routers/`, `web/` (React app), `excel/`.
- Modified: `CLAUDE.md`, `DECISIONS.md`, `docs/ROADMAP.md` §7, `backend/app/store/db.py`,
  `backend/app/api/main.py`, `backend/tests/test_architecture_boundaries.py`, `requirements.txt`, CI workflows.
- Reused: `ingestion/edgar` client (rate limit, cache, circuit breaker), `extraction/bridge/*`,
  `analytics/{normalize,history,snapshot,source,digest,brief}.py`, `export/excel.py`, `agent/*`.

## Verification (per module and end to end)
- `make check` (ruff, format, mypy strict, pytest) on SQLite **and** Postgres backends. Web and Excel run `npm run typecheck && npm test`, plus Playwright e2e.
- Cross-tenant leak tests and the RBAC permission matrix run in CI and must fail closed.
- A real-filing run on saved SEC filings for every data module. Measured results go into `eval/RESULTS.md` with N and label provenance.
- The `run` skill launches the API and web app locally. Screenshots of the key flows go into each sign-off file.
- The owner ticks `docs/enterprise/signoff/M<n>.md` before the next `/goal` starts.
- No accuracy figure, "validated" claim or Track A rate appears anywhere before P4-13 and the Track A gate (enforced by the E6-05 test).

---

## Sign-off template

Each module ends with `docs/enterprise/signoff/M<n>.md` in this shape. The agent fills in
everything except the owner's ticks and the decision line, and then stops.

```markdown
# M<n> sign-off: <module name>

- **Built by:** agent run of <date>, branch `<branch>`, commits `<sha>`…
- **Status:** awaiting owner sign-off

## What was built
| Task | What it does | Where | Tests |
|---|---|---|---|
| E<n>-01 | … | `path` | `backend/tests/...` |

## Automated checks (agent ran these; owner may re-run)
- [ ] `make check` (or the Windows equivalent) green: <counts>
- [ ] Module-specific commands: <command → result>

## What to click and check (owner)
1. [ ] <step: command or URL → what you should see>

## sec.gov spot checks (owner; at least 3, for modules that touch data)
| # | Issuer, period, line | Footnote shows | Open on sec.gov | Matches? |
|---|---|---|---|---|
| 1 | … | … | <Archives URL> | [ ] |

## Known gaps and deferred items
- …

## Owner decision
- [ ] Accept M<n>. (Date, initials.) A line then goes into `eval/RESULTS.md`.
- [ ] Changes needed: …
```

For a module that changes no data code (M0, for instance), the sec.gov spot checks are
regression checks. They confirm that numbers the store already serves still match sec.gov.
