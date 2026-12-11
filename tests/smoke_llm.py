from langchain_core.tools import tool
from pydantic import BaseModel, Field

from core.llm import get_llm

llm = get_llm()

def get_structured_llm(schema, temperature: float = 0):
    """LLM that returns a validated Pydantic object of type `schema`."""
    return get_llm(temperature).with_structured_output(
        schema, method="json_schema", strict=True
    )

# 1. Basic call
print("1. basic:", llm.invoke("Reply with the single word: ready").content)


# 2. Tool calling
@tool
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


resp = llm.bind_tools([add]).invoke("What is 17 plus 25? Use the tool.")
print("2. tool calls:", resp.tool_calls)


# 3. Structured output
class SQLQuery(BaseModel):
    sql: str = Field(description="A single PostgreSQL SELECT statement")
    explanation: str = Field(description="One-sentence explanation")


structured = llm.with_structured_output(
    SQLQuery,
    method="json_schema",
    strict=True
)
out = structured.invoke("Write SQL to count rows in a table called customers.")
print("3. structured:", out)