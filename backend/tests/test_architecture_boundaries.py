"""
Architecture boundary tests.

Enforces:
1. Only ``ingestion/edgar/`` may perform network I/O.
2. No module imports an LLM SDK: numbers are extracted deterministically. The
   one exception (ADR-011) is ``agent/llm.py``, the Track A model adapter; no
   other app module imports it, and under ``tools/`` only ``agent_eval/`` may
   import an SDK.
3. Layering: ``extraction/`` and ``classification/`` never import ``ingestion/``;
   ``store/`` imports neither; ``analytics/``, ``api/`` and ``export/`` never
   import ``ingestion/`` or ``pipeline/``;
   ``classification/`` never imports ``extraction/``.
4. Track A (ADR-011): ``agent/`` never imports ``ingestion/`` or ``pipeline/``
   and never calls a store write method.
5. Tenancy (ADR-013): code reaches tenant tables only through ``store/tenant.py``,
   which always sets the org context. No other module under ``app/`` or ``tools/``
   writes SQL against a tenant table, and the global schema defines none.
6. Security exceptions (E0-05): CI ignores the soupsieve CSS-selector advisories
   only while no code uses CSS selectors (Beautiful Soup ``select``/``css``).
"""

import ast
import re
from pathlib import Path

NETWORK_MODULES = ("httpx", "requests", "urllib.request", "socket", "aiohttp")
LLM_MODULES = ("groq", "openai", "anthropic", "ollama", "langchain")


def _get_app_root() -> Path:
    return Path(__file__).parent.parent / "app"


def _extract_imported_modules(file_path: Path) -> list[str]:
    """Parse a python file into an AST and return all imported module names."""
    tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.append(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.append(node.module)
    return modules


def _violations(
    package: str, forbidden: tuple[str, ...], exclude: str | None = None
) -> list[str]:
    root = _get_app_root()
    found: list[str] = []
    for py_file in (root / package).rglob("*.py"):
        rel = py_file.relative_to(root).as_posix()
        if exclude and rel.startswith(exclude):
            continue
        for mod in _extract_imported_modules(py_file):
            if any(mod == f or mod.startswith(f + ".") for f in forbidden):
                found.append(f"{rel} imports '{mod}'")
    return found


def test_only_edgar_client_does_network_io() -> None:
    assert _violations(".", NETWORK_MODULES, exclude="ingestion/edgar/") == []


def test_no_llm_sdk_imports() -> None:
    assert _violations(".", LLM_MODULES, exclude="agent/llm.py") == []


def test_only_the_eval_harness_loads_the_model_adapter() -> None:
    """The agent's tools, compute, gate and loop never import the SDK adapter."""
    assert _violations(".", ("app.agent.llm",)) == []
    tools_root = _get_app_root().parent / "tools"
    found = []
    for py_file in tools_root.rglob("*.py"):
        rel = py_file.relative_to(tools_root).as_posix()
        if rel.startswith("agent_eval/"):
            continue
        for mod in _extract_imported_modules(py_file):
            if any(mod == f or mod.startswith(f + ".") for f in LLM_MODULES):
                found.append(f"tools/{rel} imports '{mod}'")
    assert found == []


def test_extraction_and_classification_do_not_import_ingestion() -> None:
    assert _violations("extraction", ("app.ingestion",)) == []
    assert _violations("classification", ("app.ingestion",)) == []


def test_classification_does_not_import_extraction() -> None:
    assert _violations("classification", ("app.extraction",)) == []


def test_store_is_independent_of_ingestion_and_extraction() -> None:
    assert _violations("store", ("app.ingestion", "app.extraction")) == []


def test_analytics_and_api_never_fetch() -> None:
    """Served numbers come from stored observations, never from a live fetch."""
    assert _violations("analytics", ("app.ingestion", "app.pipeline")) == []
    assert _violations("api", ("app.ingestion", "app.pipeline")) == []
    assert _violations("export", ("app.ingestion", "app.pipeline")) == []


# Store methods that write; the agent's tools only read (ADR-011).
STORE_WRITES = (
    "add_failure",
    "upsert_issuer",
    "add_filing",
    "add_bridge",
    "set_label",
    "start_run",
    "finish_run",
    "tx",
    "execute",
    "executescript",
    "commit",
)


def test_agent_never_fetches_or_writes() -> None:
    assert _violations("agent", ("app.ingestion", "app.pipeline")) == []
    root = _get_app_root()
    found: list[str] = []
    for py_file in (root / "agent").rglob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr in STORE_WRITES:
                found.append(
                    f"{py_file.relative_to(root).as_posix()} uses .{node.attr}"
                )
            if isinstance(node, ast.ImportFrom) and any(
                a.name == "category_for" for a in node.names
            ):
                found.append(
                    f"{py_file.name} imports category_for (writes label memory)"
                )
    assert found == []


# 5. Tenancy (ADR-013, E0-04). Tenant tables are reached only through store/tenant.py.
TENANT_ACCESS_MODULE = "app/store/tenant.py"
_SQL_VERBS = r"(?:FROM|JOIN|INTO|UPDATE|TABLE(?:\s+IF\s+(?:NOT\s+)?EXISTS)?|TRUNCATE)"


def _tenant_tables() -> tuple[str, ...]:
    from app.store.tenant import TENANT_TABLES

    return TENANT_TABLES


def _tenant_sql_refs(text: str, tables: tuple[str, ...]) -> list[str]:
    """Tenant tables that ``text`` names as the target of a SQL verb."""
    names = "|".join(re.escape(t) for t in tables)
    pattern = re.compile(
        rf"\b{_SQL_VERBS}\s+[\"`]?({names})[\"`]?(?![\w.])", re.IGNORECASE
    )
    return [m.group(1) for m in pattern.finditer(text)]


def _docstring_nodes(tree: ast.AST) -> set[int]:
    found: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(
            node, ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef
        ):
            body = node.body
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)
            ):
                found.add(id(body[0].value))
    return found


def _tenant_sql_violations(tables: tuple[str, ...]) -> list[str]:
    backend = _get_app_root().parent
    found: list[str] = []
    for top in ("app", "tools"):
        for py_file in (backend / top).rglob("*.py"):
            rel = py_file.relative_to(backend).as_posix()
            if rel == TENANT_ACCESS_MODULE:
                continue
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=rel)
            docstrings = _docstring_nodes(tree)
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Constant)
                    and isinstance(node.value, str)
                    and id(node) not in docstrings
                ):
                    for table in _tenant_sql_refs(node.value, tables):
                        found.append(f"{rel}:{node.lineno} names tenant table {table}")
    return found


def test_tenant_access_module_declares_the_tenant_tables() -> None:
    tables = _tenant_tables()
    assert tables, "store/tenant.py must name the tenant tables"
    assert len(set(tables)) == len(tables)
    assert all(re.fullmatch(r"[a-z][a-z0-9_]*", t) for t in tables)


def test_tenant_sql_detector_finds_table_references() -> None:
    """Guards the detector itself, so the boundary test cannot pass vacuously."""
    tables = ("watchlists", "audit_log")
    assert _tenant_sql_refs("SELECT * FROM watchlists WHERE org_id = ?", tables) == [
        "watchlists"
    ]
    assert _tenant_sql_refs("insert into audit_log VALUES (?)", tables) == ["audit_log"]
    assert _tenant_sql_refs('UPDATE "watchlists" SET name = ?', tables) == [
        "watchlists"
    ]
    assert _tenant_sql_refs("CREATE TABLE IF NOT EXISTS audit_log (", tables) == [
        "audit_log"
    ]
    assert _tenant_sql_refs("SELECT * FROM watchlists_archive", tables) == []
    assert _tenant_sql_refs("SELECT * FROM issuers", tables) == []
    assert _tenant_sql_refs("the watchlists page", tables) == []


def test_only_the_tenant_module_names_tenant_tables_in_sql() -> None:
    assert _tenant_sql_violations(_tenant_tables()) == []


def test_global_schema_defines_no_tenant_table() -> None:
    """Public filing data is global; tenant tables live outside schema.sql (ADR-006)."""
    schema = (_get_app_root() / "store" / "schema.sql").read_text(encoding="utf-8")
    created = re.findall(
        r"CREATE\s+(?:TABLE|VIEW)\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)",
        schema,
        re.IGNORECASE,
    )
    assert created, "schema.sql parse found no tables"
    assert sorted(set(created) & set(_tenant_tables())) == []


# 6. Security exceptions (E0-05). `pip-audit` in CI ignores GHSA-mmhr-3c5m-f64f,
# GHSA-7g44-g9rc-x53w and GHSA-6655-6qjp-jx7x (soupsieve). All three need the CSS
# selector API, so the ignore holds only while no code calls it.
CSS_SELECTOR_ATTRS = ("select", "select_one", "css")


def test_no_css_selector_use_while_soupsieve_advisories_are_ignored() -> None:
    backend = _get_app_root().parent
    found: list[str] = []
    for top in ("app", "tools"):
        for py_file in (backend / top).rglob("*.py"):
            rel = py_file.relative_to(backend).as_posix()
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=rel)
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute) and node.attr in CSS_SELECTOR_ATTRS:
                    found.append(f"{rel}:{node.lineno} uses .{node.attr}")
            found += [
                f"{rel} imports '{mod}'"
                for mod in _extract_imported_modules(py_file)
                if mod == "soupsieve" or mod.startswith("soupsieve.")
            ]
    assert found == [], (
        "CSS selectors are in use: re-assess the soupsieve advisories ignored in "
        ".github/workflows/ci.yml before removing this test"
    )
