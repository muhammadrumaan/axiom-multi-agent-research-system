
from graph.workflow import build_research_graph


research_graph = build_research_graph()


def run_research_pipeline(query: str) -> dict:
    initial_state = {
        "query": query,
        "search_results": [],
        "scraped_content": [],
        "research_notes": "",
        "report": "",
        "feedback": "",
        "iteration": 0,
        "status": "running",
        "error": None,
        "token_usage": {
            "components": {},
            "totals": {
                "input_tokens": 0,
                "output_tokens": 0,
                "total_tokens": 0,
                "llm_calls": 0
            }
        }
    }

    print("\n========== RESEARCH STARTED ==========")

    result = research_graph.invoke(initial_state)

    print("\n========== RESEARCH FINISHED ==========")
    print(f"Status: {result.get('status')}")
    print(f"Iterations: {result.get('iteration')}")

    usage = result.get("token_usage", {})
    totals = usage.get("totals", {})

    print("\n========== TOKEN USAGE ==========")
    print(f"Input Tokens: {totals.get('input_tokens', 0)}")
    print(f"Output Tokens: {totals.get('output_tokens', 0)}")
    print(f"Total Tokens: {totals.get('total_tokens', 0)}")
    print(f"LLM Calls: {totals.get('llm_calls', 0)}")

    for component, component_usage in usage.get("components", {}).items():
        print(f"\n{component.upper()}:")
        print(component_usage)

    return result
