"""Tenant data access: the only module that may touch tenant tables (ADR-006, ADR-013).

Customer data (orgs, members, policies, watchlists, notes, corrections, the audit
log, API keys) is scoped to one org. Every read or write of it goes through this
module, which sets the org context on the transaction (Postgres RLS keyed on
``app.org_id`` with ``SET LOCAL``) before any statement runs. Application code
checks the same org id as well, as defence in depth. No other module writes SQL
against a tenant table; ``tests/test_architecture_boundaries.py`` enforces that.

This is the E0-04 stub. It fixes the boundary and reserves the table names.
The session itself arrives in E2-02, the schema and RLS policies in E2-01.
Until then ``tenant_session`` refuses explicitly; it never returns an unscoped
connection.
"""

from __future__ import annotations

from typing import NoReturn

# Reserved names for tenant tables (ROADMAP §4, enterprise PLAN.md). E2-01 creates
# them. Any table later added to the tenant schema is added here first, so that the
# boundary test covers it.
TENANT_TABLES: tuple[str, ...] = (
    "orgs",
    "members",
    "roles",
    "policies",
    "watchlists",
    "notes",
    "corrections",
    "audit_log",
    "api_keys",
    "saved_views",
)


class TenantSessionUnavailableError(RuntimeError):
    """Raised when tenant data is requested before the tenant store exists."""


def tenant_session(org_id: str) -> NoReturn:
    """Open a transaction scoped to ``org_id``. Not available before E2-02.

    Raises:
        ValueError: ``org_id`` is empty. A tenant session never runs unscoped.
        TenantSessionUnavailableError: always, until E2-02 builds the session.
    """
    if not org_id.strip():
        raise ValueError("org_id is required: a tenant session never runs unscoped")
    raise TenantSessionUnavailableError(
        "tenant sessions are not built yet (E2-02: Postgres RLS with "
        "SET LOCAL app.org_id); no tenant store exists"
    )
