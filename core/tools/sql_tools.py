from cachetools import TTLCache, cached
from langchain_core.tools import tool
from sqlalchemy import inspect

from core.db import execute_sql, get_engine
from core.guardrails import ALLOWED_TABLES, GuardrailError

_schema_cache = TTLCache(maxsize=1, ttl=3600)  # schema cache: 1 hour


@cached(_schema_cache)
def load_schema_text() -> str:
    insp = inspect(get_engine())
    lines = []
    for table in sorted(ALLOWED_TABLES):
        cols = ", ".join(
            f"{c['name']} {str(c['type'])}" for c in insp.get_columns(table)
        )
        lines.append(f"TABLE {table}({cols})")
        for fk in insp.get_foreign_keys(table):
            lines.append(
                f"  FK {table}.{', '.join(fk['constrained_columns'])} -> "
                f"{fk['referred_table']}.{', '.join(fk['referred_columns'])}"
            )
    return "\n".join(lines)


@tool
def get_schema() -> str:
    """Return the database tables, columns, types and foreign keys.
    Call this before writing any SQL."""
    return load_schema_text()


@tool
def run_sql(query: str) -> str:
    """Run ONE read-only PostgreSQL SELECT query and return the first rows.
    If the result starts with GUARDRAIL_BLOCKED or SQL_ERROR, fix the query and retry."""
    try:
        safe_sql, df = execute_sql(query)
    except GuardrailError as e:
        return f"GUARDRAIL_BLOCKED: {e}"
    except Exception as e:
        return f"SQL_ERROR: {str(e)[:500]}"
    preview = df.head(20).to_string(index=False)
    return f"Executed: {safe_sql}\nRows returned: {len(df)}\n{preview}"