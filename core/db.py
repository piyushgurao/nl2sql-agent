import time

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

from core.config import settings
from core.guardrails import validate_sql

_engine = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.database_url, pool_pre_ping=True, pool_recycle=300
        )
    return _engine


def execute_sql(sql: str) -> tuple[str, pd.DataFrame]:
    """Validate, then run a query. Returns (safe_sql, dataframe)."""
    safe_sql = validate_sql(sql)
    last_error = None
    for attempt in range(3):  # retry covers Neon waking from idle
        try:
            with get_engine().connect() as conn:
                conn.execute(text("SET TRANSACTION READ ONLY"))
                df = pd.read_sql(text(safe_sql), conn)
            return safe_sql, df
        except OperationalError as e:
            last_error = e
            time.sleep(2 * (attempt + 1))
    raise last_error