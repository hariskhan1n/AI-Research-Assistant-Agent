
import logging
from app.config import tavily


logger = logging.getLogger(__name__)


# 1. Web Search
def web_search(query: str) -> list[dict]:

    logger.info("Searching the web: %s", query)

    try:
        response = tavily.invoke(query)

        if isinstance(response, dict):
            results = response.get("results", [])

        elif isinstance(response, list):
            results = response

        else:
            results = []

        normalized_results = []

        for result in results:

            if not isinstance(result, dict):
                continue

            normalized_results.append({
                "title": result.get("title", "Untitled"),
                "url": result.get("url", ""),
                "content": (
                    result.get("content")
                    or result.get("snippet", "")
                ),
                "query": query
            })

        return normalized_results

    except Exception:
        logger.exception("Web search failed for query: %s", query)
        return []


# 2. Collect Sources
def collect_sources(queries: list[str]) -> list[dict]:

    logger.info("Collecting research sources")

    sources = []
    seen_urls = set()

    for query in queries:

        results = web_search(query)

        for result in results:

            url = result.get("url", "")

            if not url or url in seen_urls:
                continue

            seen_urls.add(url)

            result["id"] = f"S{len(sources) + 1}"

            sources.append(result)

    return sources


# 3. Serialize Sources
def serialize_sources(sources: list[dict]) -> str:

    import json

    return json.dumps(
        sources,
        indent=2,
        ensure_ascii=False
    )
