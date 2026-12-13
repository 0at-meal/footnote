# ADR-013: Enterprise program. Gates govern claims, not code

- **Status:** Accepted (owner decisions of 2026-12-13, nine-question interview)
- **Date:** 2026-12-13
- **Deciders:** owner; drafted by the agent run of 2026-12-13 (task E0-01)
- **Phase introduced:** none. This record changes how phases apply (see Decision 2)
- **Supersedes in part:** ADR-009 (the auth provider row only), ADR-010 §2 (the "Alembic
  deferred" sentence only). Neither record is edited, as the ADR rules require.

## Context

Footnote is a working local demo:
- EDGAR ingest for 50 issuers over 8 quarters;
- a deterministic bridge engine with sum and XBRL tie-outs;
- an append-only SQLite store;
- analytics, a FastAPI read API with no auth and a single-file web app;
- an Excel export;
- Track A (an agent that cites numbers by reference, an MCP server and a credit brief).

There are no tenants, no hosting, no customer workflow and no Excel add-in.

The owner wants Footnote to become an enterprise web app for two buyers: credit/lev-fin
analysts and equity/forensic analysts. CLAUDE.md blocks this. It allows only Phase 0
tickets, and it forbids an API, UI, database or orchestration layer before the phase that
introduces it. Phase 0's exit gate is open on owner-only rows (ICP interviews, spec review).
ADR-010 built Phases 1–4 engineering ahead of that gate once, for an investor meeting. It
did not change the rule.

On 2026-12-13 the owner approved an enterprise program of fourteen modules (M0–M13). The full
plan, task list and sign-off template are in [docs/enterprise/PLAN.md](../enterprise/PLAN.md).

## Decision

1. **The current program is the enterprise modules.** Modules M0 to M13 run in the order in
   PLAN.md, one module per `/goal`. Tasks are numbered `E<module>-NN` (for example E2-03).
   Each task is ≤1 day, covers one concern, lands as one PR with tests, and passes
   `make check`. Web and Excel tasks also need a green typecheck and `npm test`.
2. **Phase gates govern claims, not code.** The exit gates in ROADMAP §7 and the Track A
   gate stay exactly as written. They still decide, and are the only things that decide:
   - whether any accuracy figure, tie-out rate or Track A rate is shown to customers or
     published (still blocked until P4-13, and for Track A until its gate is also met);
   - whether anything may be called "validated", "verified accuracy" or "phase complete";
   - pricing and selling claims (Phase 4 and 5 gates).

   They no longer stop code from being built. These CLAUDE.md lines are therefore replaced:
   "work only on tickets of the current phase" and "do not build an API, UI, database or
   orchestration layer before the phase that introduces it". Phase 0 stays the current
   *phase* for claims.
3. **A module closes only when the owner signs it off.**
   - The agent finishes every task, with tests.
   - It runs the module on real saved SEC filings where the module touches data.
   - It writes `docs/enterprise/signoff/M<n>.md`: what to click and check, plus at least 3
     sec.gov spot checks.
   - Then it stops. The module is done only after the owner ticks that file, and a line then
     goes into `eval/RESULTS.md`. The next module does not start before that.
4. **WorkOS replaces Clerk** for auth, orgs, SSO and SCIM (ROADMAP P4-02, ADR-009 auth row).
   Why:
   - the AuthKit free tier covers the $0 phase;
   - SSO and SCIM are priced per customer connection, so they pass through to the customer
     who asks for them;
   - enterprise buyers expect SAML/OIDC SSO and directory sync, and with WorkOS these are a
     config switch rather than a migration.

   Prices are re-checked on workos.com when the account is opened (E1-09, owner).
5. **Stack.**
   - A React + TypeScript + Vite web app under `web/` replaces the single-file
     `web/index.html`. The old page is retired behind a flag in E3-12, and the static demo
     export keeps working.
   - An Office.js Excel add-in under `excel/` uses a shared runtime and the add-in-only XML
     manifest, because the unified manifest does not support custom functions.
   - Postgres access uses psycopg 3 and raw SQL with numbered migrations. This matches the
     raw-SQL `Store` and avoids an ORM. SQLite stays for local runs, development and tests.
6. **Hosting stays at $0 (ADR-009)**, on Neon, R2, Cloud Run and Cloudflare Pages. It is
   built so that moving to a paid tier is a config change. The migration triggers in ROADMAP
   §6 are unchanged. Billing is deferred.
7. **Hard rules are unchanged.** All of these still hold:
   - no LLM produces or alters a served number, and the Track A agent cites values by ID
     only (ADR-011);
   - no silent failure;
   - every value keeps its as-reported string and a Locator;
   - observations are append-only;
   - public filing data is global, and customer data is tenant-scoped (ADR-006);
   - nothing is fabricated: no URLs, CIKs, emails or labels;
   - only `ingestion/edgar/` touches the network, apart from the ADR-011 model adapter;
   - nothing is called done before it has run on a real saved filing and a human has checked
     the output.
8. **New boundary rules**, enforced by `backend/tests/test_architecture_boundaries.py`:
   - application code reaches tenant tables only through `backend/app/store/tenant.py`,
     which always sets the org context. Enforced from E0-04;
   - `web/` and `excel/` never compute a served number. They render API values and show each
     value's `obs_id`. Enforced when those packages first exist (E3-01, E8-01).
9. **Still gated by their own records:**
   - a licensed transcript feed needs ADR-014, which the owner decides; EDGAR-filed
     transcripts need no ADR;
   - LLM label suggestions still follow P3-08.

## Consequences

- Code for tenancy, auth, the new web app, the add-in and universe-scale ingest can be built
  now, in module order. No result from it may be sold or published as validated before the
  relevant gate is met.
- Each module has a human checkpoint (the sign-off file). This keeps the rule that a person
  checks real output, at module rather than ticket granularity.
- CLAUDE.md, ROADMAP §7 and ARCHITECTURE.md point to the enterprise plan. Phase tickets that
  a module covers (for example P4-02 under E2-01 to E2-03) are done through the module task
  and cross-referenced there.
- Auth vendor lock-in moves from Clerk to WorkOS. The app checks a standard JWT behind one
  middleware (E2-03), so a later switch is contained.
