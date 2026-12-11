from langchain.agents import create_agent
from langchain_core.messages import ToolMessage

from core.llm import get_llm
from core.prompts import build_system_prompt
from core.tools.sql_tools import get_schema, run_sql

MAX_HISTORY_MESSAGES = 10


def build_agent():
    return create_agent(
        model=get_llm(),
        tools=[get_schema, run_sql],
        system_prompt=build_system_prompt(),
    )


def extract_last_sql(messages) -> str | None:
    """Find the SQL that actually ran, from run_sql tool results."""
    for m in reversed(messages):
        if isinstance(m, ToolMessage) and m.name == "run_sql":
            text = str(m.content)
            if text.startswith("Executed: "):
                return text.split("\n", 1)[0].removeprefix("Executed: ")
    return None


def ask(agent, history: list[dict], question: str):
    """Run one turn. Returns (answer, sql, new_history).

    History keeps only user questions and final answers, not tool traces.
    That keeps tokens low and avoids broken tool-call pairs when trimming.
    """
    messages = history + [{"role": "user", "content": question}]
    result = agent.invoke({"messages": messages}, config={"recursion_limit": 12})

    answer = result["messages"][-1].content
    sql = extract_last_sql(result["messages"])

    new_history = (
        history
        + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]
    )[-MAX_HISTORY_MESSAGES:]
    return answer, sql, new_history