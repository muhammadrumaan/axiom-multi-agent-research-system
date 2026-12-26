
"""
Web Scraping Tool using BeautifulSoup
"""

import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from langchain.tools import tool


@tool
def web_scrape_tool(url: str) -> str:
    """
    Scrape readable webpage content using BeautifulSoup.
    Returns extracted text or an identifiable error message.
    """

    try:
        parsed_url = urlparse(url)

        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            return "ERROR: Invalid or unsupported URL."

        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"
            }
        )

        # Reject HTTP errors such as 403, 404 and 500.
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "").lower()

        if "text/html" not in content_type:
            return "ERROR: URL did not return an HTML webpage."

        soup = BeautifulSoup(response.content, "html.parser")

        # Remove irrelevant page elements.
        for tag in soup([
            "script", "style", "nav", "footer",
            "header", "aside", "form", "noscript", "svg"
        ]):
            tag.decompose()

        # Prefer the main article content.
        main_content = (
            soup.find("article")
            or soup.find("main")
            or soup.body
            or soup
        )

        text = main_content.get_text(separator=" ", strip=True)

        # Normalize whitespace.
        text = re.sub(r"\s+", " ", text).strip()

        if not text:
            return "ERROR: No readable content found on the webpage."

        return text[:8000]

    except requests.exceptions.Timeout:
        return "ERROR: Website request timed out."

    except requests.exceptions.HTTPError as exc:
        return f"ERROR: HTTP request failed: {exc}"

    except requests.exceptions.RequestException as exc:
        return f"ERROR: Website request failed: {exc}"

    except Exception as exc:
        return f"ERROR: Scraping failed: {exc}"
