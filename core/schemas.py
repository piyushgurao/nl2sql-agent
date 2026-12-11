from pydantic import BaseModel, Field


class SQLQuery(BaseModel):
    sql: str = Field(description="A single PostgreSQL SELECT statement, no semicolon-separated extras")
    explanation: str = Field(description="One-sentence plain-English explanation of what the query does")
    tables_used: list[str] = Field(description="Names of the tables the query reads")