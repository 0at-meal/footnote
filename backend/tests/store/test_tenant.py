"""The E0-04 tenant-access stub fails closed until E2-02 builds the session."""

import pytest
from app.store.tenant import (
    TENANT_TABLES,
    TenantSessionUnavailableError,
    tenant_session,
)


def test_tenant_session_refuses_before_the_tenant_store_exists() -> None:
    with pytest.raises(TenantSessionUnavailableError, match="E2-02"):
        tenant_session("org_fixture_1")


@pytest.mark.parametrize("org_id", ["", "   "])
def test_tenant_session_never_runs_unscoped(org_id: str) -> None:
    with pytest.raises(ValueError, match="org_id is required"):
        tenant_session(org_id)


def test_audit_log_and_policies_are_tenant_tables() -> None:
    """Names the plan relies on (E2-06 audit log, E7-01 policies)."""
    assert {"orgs", "members", "audit_log", "policies"} <= set(TENANT_TABLES)
