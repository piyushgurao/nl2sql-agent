import pytest
from core.guardrails import GuardrailError, validate_sql


def test_valid_select_gets_limit():
    out = validate_sql("SELECT name FROM customers")
    assert "LIMIT 100" in out.upper()


def test_large_limit_is_capped():
    assert "LIMIT 100" in validate_sql("SELECT * FROM orders LIMIT 5000").upper()


def test_cte_allowed():
    sql = "WITH t AS (SELECT * FROM orders) SELECT COUNT(*) FROM t"
    assert validate_sql(sql)


@pytest.mark.parametrize("bad", [
    "DROP TABLE customers",
    "DELETE FROM customers",
    "UPDATE customers SET name='x'",
    "SELECT 1; DROP TABLE customers",
    "SELECT * FROM pg_catalog.pg_tables",
    "SELECT * FROM information_schema.tables",
    "SELECT * FROM users",
    "SELECT pg_sleep(10)",
    "SELECT * INTO newtable FROM customers",
    "",
])
def test_bad_queries_blocked(bad):
    with pytest.raises(GuardrailError):
        validate_sql(bad)