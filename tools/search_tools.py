import os
from agno.tools.tavily import TavilyTools
from tavily import TavilyClient


def get_tavily_toolkit() -> TavilyTools:
    """Returns a configured TavilyTools instance for general web search."""
    return TavilyTools(
        search=True,
        max_tokens=8000,
        search_depth="basic", 
    )


def search_instagram_and_reddit_gems(destination: str, query_focus: str = "hidden gems") -> str:
    """Searches Instagram reels/posts and Reddit threads for underrated or aesthetic travel spots.

    Args:
        destination: The city or region being researched (e.g., "Jaipur", "Kyoto").
        query_focus: What to look for (e.g., "hidden gems", "aesthetic cafes", "sunset spots").

    Returns:
        Formatted search snippets with titles, URLs, and descriptions.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "Error: TAVILY_API_KEY is not set."

    client = TavilyClient(api_key=api_key)
    query = (
        f'(site:instagram.com/reel OR site:instagram.com/p OR site:reddit.com) '
        f'"{destination}" {query_focus}'
    )
    results = client.search(query=query, max_results=6, search_depth="basic")

    lines = []
    for item in results.get("results", []):
        title = item.get("title", "No title")
        url = item.get("url", "")
        content = item.get("content", "")
        lines.append(f"- **{title}** ({url})\n  {content}")

    return "\n".join(lines) if lines else "No social results found."