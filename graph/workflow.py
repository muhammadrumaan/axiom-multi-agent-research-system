import json

from langgraph.graph import StateGraph, START, END
from token_tracing import TokenUsageTracker, update_token_usage

from graph.state import ResearchState

from agents import (
    build_reader_agent,
    writer_chain,
    critic_chain
)

from tools import (
    web_search_tool,
    web_scrape_tool
)

# Configuration
MAX_PAGES_TO_SCRAPE = 5
MIN_CONTENT_LENGTH = 300
MAX_ITERATIONS = 2

# NODE 1: SEARCH
def search_node(state: ResearchState) -> dict:

    print("\n--- Search Node ---\n")
    try:
        raw_results = web_search_tool.invoke({"query": state["query"]})
        results = json.loads(raw_results)
        valid_results = [ result for result in results if isinstance(result, dict) and result.get("url")]

        if not valid_results:
            return {
                "search_results": [],
                "status": "failed",
                "error": "No valid URLs returned by search."
            }
        print(f"Found {len(valid_results)} valid URLs.")

        return {
            "search_results": valid_results,
            "status": "running",
            "error": None
        }

    except Exception as exc:
        return {
            "status": "failed",
            "error": f"Search failed: {exc}"
        }


# NODE 2: SCRAPE
def scrape_node(state: ResearchState) -> dict:

    print("\n--- Scrape Node ---\n")
    scraped_content = []

    for result in state["search_results"][:MAX_PAGES_TO_SCRAPE]:

        url = result["url"]

        try:
            content = web_scrape_tool.invoke({
                "url": url
            })

            if not isinstance(content, str):
                continue

            content = content.strip()

            if content.startswith("ERROR:"):
                print(f"Scraping failed: {url}")
                continue

            if len(content) < MIN_CONTENT_LENGTH:
                print(f"Insufficient content: {url}")
                continue

            scraped_content.append({
                "title": result.get("title", "Untitled"),
                "url": url,
                "content": content,
                "score": result.get("score")
            })

            print(f"Successfully scraped: {url}")

        except Exception as exc:
            print(f"Error scraping {url}: {exc}")

    if not scraped_content:
        return {
            "scraped_content": [],
            "status": "failed",
            "error": "No webpages could be successfully scraped."
        }

    print(f"Successfully scraped {len(scraped_content)} webpages.")

    return {
        "scraped_content": scraped_content,
        "status": "running",
        "error": None
    }


# NODE 3: READER
def reader_node(state: ResearchState) -> dict:

    print("\n--- Reader Node ---\n")
    reader_agent = build_reader_agent()
    tracker = TokenUsageTracker()

    reader_agent_context = "\n\n".join(
        f"Title: {page['title']}\n"
        f"URL: {page['url']}\n"
        f"Content:\n{page['content']}"

        for page in state["scraped_content"]
    )

    try:
        reader_agent_result = reader_agent.invoke({
            "messages": [{
                "role": "user",
                "content": (
                    f"Research question: {state['query']}\n\n"
                    "Analyze the following scraped webpages. "
                    "Extract relevant facts, key findings, statistics, "
                    "contradictions and limitations. "
                    "Preserve exact source URLs. "
                    "Do not introduce unsupported information.\n\n"
                    f"{reader_agent_context}"
                )
            }],

        }, config={"callbacks": [tracker]})

        research_notes = reader_agent_result["messages"][-1].content

        if not isinstance(research_notes, str) or not research_notes.strip():
            raise ValueError("Reader returned empty research notes.")
        print("Research Analysis Completed")

        return {
            "research_notes": research_notes,
            "token_usage": update_token_usage(
                state.get("token_usage", {}),
                "reader_agent",
                tracker.get_usage()
            ),
            "status": "running",
            "error": None
        }

    except Exception as exc:
        return {
            "token_usage": update_token_usage(
                state.get("token_usage", {}),
                "reader_agent",
                tracker.get_usage()
            ),
            "status": "failed",
            "error": f"Reader failed: {exc}"
        }


# NODE 4: WRITER
def writer_node(state: ResearchState) -> dict:

    print("\n--- Writer Node ---\n")
    tracker = TokenUsageTracker()
    try:
        report = writer_chain.invoke({
            "query": state["query"],
            "research_notes": state["research_notes"],
            "feedback": state.get("feedback", "")
        }, config={"callbacks": [tracker]})

        if not isinstance(report, str) or not report.strip():
            raise ValueError("Writer returned an empty report.")

        print("Research report generated.")

        return {
            "report": report,
            "iteration": state.get("iteration", 0) + 1,
            "token_usage": update_token_usage(
                state.get("token_usage", {}),
                "writer_agent",
                tracker.get_usage()
            ),
            "status": "running",
            "error": None
        }

    except Exception as exc:
        return {
            "token_usage": update_token_usage(
                state.get("token_usage", {}),
                "writer_agent",
                tracker.get_usage()
            ),
            "status": "failed",
            "error": f"Writer failed: {exc}"
        }


# NODE 5: CRITIC
def critic_node(state: ResearchState) -> dict:

    print("\n--- Critic Node ---\n")
    tracker = TokenUsageTracker()
    try:
        feedback = critic_chain.invoke({
            "research_report": state["report"]
        }, config={"callbacks": [tracker]})

        if not isinstance(feedback, str) or not feedback.strip():
            raise ValueError("Critic returned empty feedback.")

        print("Critic evaluation completed.")

        # Mark workflow as completed after the final iteration
        status = (
            "completed"
            if state.get("iteration", 0) >= MAX_ITERATIONS
            else "running"
        )


        return {
            "feedback": feedback,
            "token_usage": update_token_usage(
                state.get("token_usage", {}),
                "critic_agent",
                tracker.get_usage()
            ),
            "status": status,
            "error": None
        }

    except Exception as exc:
        return {
            "token_usage": update_token_usage(
                state.get("token_usage", {}),
                "critic_agent",
                tracker.get_usage()
            ),
            "status": "completed_with_warnings",
            "error": f"Critic failed: {exc}"
        }


# Conditional Routing
def route_after_search(state: ResearchState):

    if state.get("status") == "failed":
        return "end"

    return "scraper"


def route_after_scraping(state: ResearchState):

    if state.get("status") == "failed":
        return "end"

    return "reader"


def route_after_reader(state: ResearchState):

    if state.get("status") == "failed":
        return "end"

    return "writer"


def route_after_critic(state: ResearchState):

    if state.get("status") == "completed_with_warnings":
        return "end"

    if state.get("iteration", 0) >= MAX_ITERATIONS:
        return "end"

    # A second writing pass uses the critic's feedback.
    return "writer"


# Build LangGraph Workflow
def build_research_graph():
    workflow = StateGraph(ResearchState)

    # Register nodes
    workflow.add_node("search", search_node)
    workflow.add_node("scraper", scrape_node)
    workflow.add_node("reader", reader_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("critic", critic_node)

    # Entry point
    workflow.add_edge(START, "search")

    # Main pipeline
    workflow.add_conditional_edges(
        "search",
        route_after_search,
        {
            "scraper": "scraper",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "scraper",
        route_after_scraping,
        {
            "reader": "reader",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "reader",
        route_after_reader,
        {
            "writer": "writer",
            "end": END
        }
    )

    workflow.add_edge("writer", "critic")

    workflow.add_conditional_edges(
        "critic",
        route_after_critic,
        {
            "writer": "writer",
            "end": END
        }
    )

    return workflow.compile()
