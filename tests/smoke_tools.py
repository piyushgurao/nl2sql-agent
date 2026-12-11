from core.tools.sql_tools import get_schema, run_sql

print(get_schema.invoke({}))
print(run_sql.invoke({"query": "SELECT country, COUNT(*) AS n FROM customers GROUP BY country ORDER BY n DESC"}))
print(run_sql.invoke({"query": "DROP TABLE customers"}))
print(run_sql.invoke({"query": "SELECT * FROM users"}))