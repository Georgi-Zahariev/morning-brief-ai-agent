import os
from urllib.parse import urlparse

from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

MAX_RESULTS = {"high": 5, "medium": 3, "low": 3}


def research(config: dict) -> list[dict]:
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

    excluded_domains = {
        urlparse(d).netloc or d
        for d in config.get("sources", {}).get("excluded", [])
    }

    findings = []
    for topic in config.get("topics", []):
        name = topic["name"]
        keywords = topic.get("keywords", [])
        priority = topic.get("priority", "medium")

        query = f"{name}: {', '.join(keywords)}" if keywords else name
        max_results = MAX_RESULTS.get(priority, 3)

        try:
            response = client.search(
                query,
                max_results=max_results,
                topic="news",
                days=3,
                include_answer=False,
            )
        except Exception as e:
            raise RuntimeError(f"Tavily search failed for topic '{name}': {e}") from e

        results = [
            {
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", ""),
            }
            for r in response.get("results", [])
            # Strip results from excluded domains
            if urlparse(r.get("url", "")).netloc not in excluded_domains
        ]

        if findings == [] and results:
            print(f"  [debug] latest result: {results[0]['title']} ({results[0]['url']})")

        findings.append({"topic": name, "priority": priority, "results": results})

    return findings
