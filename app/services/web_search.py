"""Web search service — provides search capabilities for L2 OSINT agent.

Uses Brave Search API. Can be swapped for other providers.
Falls back to a no-op if no API key is configured.
"""

import logging
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

BRAVE_SEARCH_URL = "https://api.search.brave.com/res/v1/web/search"


async def brave_search(query: str, count: int = 10) -> dict[str, Any]:
    """Search the web using Brave Search API."""
    if not settings.brave_search_api_key:
        logger.warning("No Brave Search API key configured, returning empty results")
        return {"results": [], "query": query, "note": "No search API key configured"}

    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-Subscription-Token": settings.brave_search_api_key,
    }
    params = {"q": query, "count": count}

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(BRAVE_SEARCH_URL, headers=headers, params=params)
        resp.raise_for_status()
        data = resp.json()

    # Simplify results for the LLM
    results = []
    for item in data.get("web", {}).get("results", []):
        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "description": item.get("description", ""),
            "age": item.get("age", ""),
        })

    return {"results": results, "query": query}
