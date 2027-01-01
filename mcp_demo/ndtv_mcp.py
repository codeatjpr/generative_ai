from fastmcp import FastMCP
import feedparser
from datetime import datetime, timezone
from typing import Optional

mcp = FastMCP("NDTV")

# NDTV RSS feeds
NDTV_FEEDS = {
    "top": "https://feeds.feedburner.com/ndtvnews-top-stories",
    "latest": "https://feeds.feedburner.com/ndtvnews-latest",
    "india": "https://feeds.feedburner.com/ndtvnews-india-news",
}


@mcp.tool()
def get_ndtv_news(
    category: str = "top",
    limit: int = 10
) -> dict:
    """
    Fetch latest news from NDTV RSS feeds.

    Args:
        category: top, latest, or india
        limit: Number of news articles to return (1-50)

    Returns:
        List of news articles with title, summary,
        published date and article URL.
    """

    category = category.lower().strip()

    if category not in NDTV_FEEDS:
        return {
            "error": "Invalid category",
            "available_categories": list(NDTV_FEEDS.keys())
        }

    limit = max(1, min(limit, 50))

    try:
        feed_url = NDTV_FEEDS[category]
        feed = feedparser.parse(feed_url)

        if feed.bozo and not feed.entries:
            return {"error": "Unable to fetch NDTV RSS feed"}

        news_items = []

        for entry in feed.entries[:limit]:

            published = entry.get("published", "")

            news_items.append({
                "title": entry.get("title", ""),
                "summary": entry.get("summary", ""),
                "published": published,
                "url": entry.get("link", ""),
                "source": "NDTV.com"
            })

        return {
            "source": "NDTV.com",
            "category": category,
            "total_articles": len(news_items),
            "news": news_items
        }

    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def search_ndtv_news(
    keyword: str,
    category: str = "latest",
    limit: int = 10
) -> dict:
    """
    Search NDTV RSS headlines and descriptions
    using a keyword.
    """

    result = get_ndtv_news(category, 50)

    if "error" in result:
        return result

    keyword = keyword.lower().strip()

    matching_news = [
        item for item in result["news"]
        if keyword in (
            item["title"] + " " + item["summary"]
        ).lower()
    ]

    return {
        "keyword": keyword,
        "total_matches": len(matching_news[:limit]),
        "news": matching_news[:max(1, min(limit, 50))]
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")