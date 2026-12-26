
"""
Web Search Tool using Tavily
"""

import json
import os

from dotenv import load_dotenv
from tavily import TavilyClient
from langchain.tools import tool

load_dotenv()


@tool
def web_search_tool(query: str) -> str:
    """
    Search the web using Tavily.

    Returns structured search results containing title, URL,
    content snippet and relevance score.
    """

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise RuntimeError("TAVILY_API_KEY is not configured.")

    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    try:
        client = TavilyClient(api_key=api_key)

        response = client.search(
            query=query.strip(),
            max_results=5,
            search_depth="advanced"
        )

        results = []
        seen_urls = set()

        for item in response.get("results", []):
            url = item.get("url")

            if not url or url in seen_urls:
                continue

            seen_urls.add(url)

            results.append({
                "title": item.get("title") or "Untitled",
                "url": url,
                "content": item.get("content") or "",
                "score": item.get("score")
            })

        return json.dumps(results, indent=2)

    except Exception as exc:
        raise RuntimeError(f"Tavily search failed: {exc}") from exc
