import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError

ALLOWED_TABLES = {"customers", "products", "orders", "order_items"}
MAX_ROWS = 100
BLOCKED_FUNCTIONS = {
    "pg_sleep", "pg_read_file", "pg_ls_dir", "pg_read_binary_file",
    "lo_import", "lo_export", "dblink", "set_config", "current_setting",
    "pg_terminate_backend", "pg_cancel_backend",
}
# Looked up by name so this works across sqlglot versions
_FORBIDDEN_NAMES = [
    "Insert", "Update", "Delete", "Drop", "Create", "Alter", "AlterTable",
    "Command", "Merge", "TruncateTable", "Into", "Lock", "Copy",
]
FORBIDDEN_NODES = tuple(
    getattr(exp, n) for n in _FORBIDDEN_NAMES if hasattr(exp, n)
)


class GuardrailError(Exception):
    """Raised when a generated query violates a safety rule."""


def validate_sql(sql: str) -> str:
    """Return a safe, limited version of the query, or raise GuardrailError."""
    if not sql or not sql.strip():
        raise GuardrailError("Empty query.")

    try:
        statements = [s for s in sqlglot.parse(sql, read="postgres") if s is not None]
    except ParseError as e:
        raise GuardrailError(f"Could not parse SQL: {e}")

    if len(statements) != 1:
        raise GuardrailError("Exactly one SQL statement is allowed.")

    stmt = statements[0]

    if not isinstance(stmt, (exp.Select, exp.Union, exp.Subquery)):
        raise GuardrailError("Only SELECT queries are allowed.")

    for node in stmt.walk():
        if isinstance(node, FORBIDDEN_NODES):
            raise GuardrailError(f"Forbidden operation: {type(node).__name__}.")

    # Function blocklist
    for func in stmt.find_all(exp.Func):
        name = func.name if isinstance(func, exp.Anonymous) else func.sql_name()
        if name.lower() in BLOCKED_FUNCTIONS:
            raise GuardrailError(f"Function not allowed: {name}.")

    # Table allow-list (CTE names are not real tables)
    cte_names = {c.alias_or_name.lower() for c in stmt.find_all(exp.CTE)}
    for table in stmt.find_all(exp.Table):
        name = table.name.lower()
        if name in cte_names:
            continue
        if table.db and table.db.lower() != "public":
            raise GuardrailError(f"Schema not allowed: {table.db}.")
        if name not in ALLOWED_TABLES:
            raise GuardrailError(f"Table not allowed: {table.name}.")

    # Enforce a row limit
    limit_node = stmt.args.get("limit")
    needs_limit = True
    if limit_node is not None:
        try:
            needs_limit = int(limit_node.expression.name) > MAX_ROWS
        except (ValueError, AttributeError):
            needs_limit = True
    if needs_limit:
        stmt = stmt.limit(MAX_ROWS)

    return stmt.sql(dialect="postgres", comments=False)