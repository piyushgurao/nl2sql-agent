from core.agent import ask, build_agent


def main():
    agent = build_agent()
    history: list[dict] = []
    print("NL2SQL agent ready. Type 'exit' to quit.\n")
    while True:
        q = input("You: ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        if not q:
            continue
        try:
            answer, sql, history = ask(agent, history, q)
        except Exception as e:
            print(f"Error: {e}\n")
            continue
        if sql:
            print(f"\n[SQL] {sql}")
        print(f"\nAgent: {answer}\n")


if __name__ == "__main__":
    main()