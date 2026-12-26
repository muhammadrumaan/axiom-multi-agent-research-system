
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
        "error": None
    }

    print("\n========== RESEARCH STARTED ==========")

    result = research_graph.invoke(initial_state)

    print("\n========== RESEARCH FINISHED ==========")
    print(f"Status: {result.get('status')}")
    print(f"Iterations: {result.get('iteration')}")

    return result
