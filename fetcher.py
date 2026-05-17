"""Async content fetching from HN, Reddit, GitHub, Dev.to, ArXiv."""

import asyncio
import re
import logging
from datetime import datetime
from typing import Optional

import httpx

from config import (
    HN_TOP_STORIES, HN_ITEM,
    REDDIT_BASE, REDDIT_SUBREDDITS,
    GITHUB_SEARCH, GITHUB_QUERIES,
    DEVTO_ARTICLES, DEVTO_TAGS,
    ARXIV_API, ARXIV_QUERIES,
    CACHE_TTL_MINUTES, AI_KEYWORDS,
)

logger = logging.getLogger(__name__)

# Category assignment: keyword → category slug
CATEGORY_RULES = [
    (["vibe coding", "vibecoding", "claude code", "cursor ide", "ai coding",
      "ai-assisted", "copilot", "code generation", "ai developer", "ai powered app",
      "ai app builder", "ai built"], "vibecoding"),
    (["tutorial", "how to", "guide", "learn", "course", "getting started",
      "hands-on", "step by step", "introduction to", "101", "beginner",
      "build your", "from scratch", "fine-tun", "deploy", "rag "], "tutorials"),
    (["art", "design", "creative", "generative", "music", "image generation",
      "stable diffusion", "midjourney", "photography", "film", "style",
      "aesthetic", "visual", "draw", "painting", "lora", "architecture"],
     "creative"),
]

# Sources that are always news
NEWS_SOURCES = {"Nature", "EU Commission", "Anthropic Blog", "OpenAI Blog", "Google Research",
                "NVIDIA", "Meta AI", "Reuters", "The Verge", "TechCrunch", "Wired"}


def categorize_article(title: str, summary: str, source: str = "", tags: str = "") -> str:
    text = f"{title} {summary} {tags}".lower()

    if source in NEWS_SOURCES:
        return "news"

    for keywords, category in CATEGORY_RULES:
        for kw in keywords:
            if kw in text:
                return category

    # Check if title has AI keywords → news
    if any(kw in text for kw in AI_KEYWORDS[:20]):
        return "news"

    return "news"


async def fetch_hackernews(client: httpx.AsyncClient) -> list[dict]:
    """Fetch AI-related posts from Hacker News."""
    articles = []
    try:
        resp = await client.get(HN_TOP_STORIES, timeout=10)
        story_ids = resp.json()[:50]

        # Fetch stories in parallel batches
        for i in range(0, len(story_ids), 10):
            batch = story_ids[i:i + 10]
            tasks = [client.get(HN_ITEM.format(sid), timeout=10) for sid in batch]
            responses = await asyncio.gather(*tasks, return_exceptions=True)

            for resp_item in responses:
                if isinstance(resp_item, Exception):
                    continue
                try:
                    item = resp_item.json()
                except Exception:
                    continue

                if not item or item.get("type") != "story":
                    continue

                title = item.get("title", "")
                if not any(kw in title.lower() for kw in AI_KEYWORDS):
                    continue

                articles.append({
                    "external_id": str(item.get("id", "")),
                    "title": title,
                    "url": item.get("url", f"https://news.ycombinator.com/item?id={item.get('id')}"),
                    "source": "Hacker News",
                    "source_icon": "🔶",
                    "category": categorize_article(title, item.get("text", "") or ""),
                    "summary": (item.get("text", "") or "")[:500],
                    "author": item.get("by", ""),
                    "published_at": datetime.fromtimestamp(item.get("time", 0)).isoformat(),
                    "points": item.get("score", 0),
                    "comment_count": item.get("descendants", 0),
                    "tags": "hackernews",
                })
    except Exception as e:
        logger.warning(f"HackerNews fetch failed: {e}")

    return articles


async def fetch_reddit(client: httpx.AsyncClient) -> list[dict]:
    """Fetch AI-related posts from Reddit subreddits."""
    articles = []
    headers = {"User-Agent": "AI-Frontier-News/1.0"}

    for subreddit in REDDIT_SUBREDDITS:
        try:
            url = f"{REDDIT_BASE}/{subreddit}/hot.json?limit=15"
            resp = await client.get(url, headers=headers, timeout=10)
            data = resp.json()

            for post in data.get("data", {}).get("children", []):
                p = post["data"]
                title = p.get("title", "")
                selftext = p.get("selftext", "")

                articles.append({
                    "external_id": p.get("id", ""),
                    "title": title,
                    "url": f"https://reddit.com{p.get('permalink', '')}",
                    "source": f"Reddit r/{subreddit}",
                    "source_icon": "🤖" if subreddit == "MachineLearning" else "💬",
                    "category": categorize_article(title, selftext),
                    "summary": (selftext or title)[:500],
                    "author": p.get("author", ""),
                    "published_at": datetime.fromtimestamp(p.get("created_utc", 0)).isoformat(),
                    "points": p.get("score", 0),
                    "comment_count": p.get("num_comments", 0),
                    "tags": f"reddit,{subreddit}",
                })
        except Exception as e:
            logger.warning(f"Reddit {subreddit} fetch failed: {e}")

    return articles


async def fetch_github(client: httpx.AsyncClient) -> list[dict]:
    """Fetch trending AI repositories from GitHub."""
    articles = []
    headers = {"Accept": "application/vnd.github.v3+json"}

    for query, default_category in GITHUB_QUERIES:
        try:
            url = f"{GITHUB_SEARCH}?q={query}&sort=stars&order=desc&per_page=10"
            resp = await client.get(url, headers=headers, timeout=15)
            if resp.status_code != 200:
                logger.warning(f"GitHub API returned {resp.status_code}")
                continue
            data = resp.json()

            for repo in data.get("items", []):
                title = repo.get("full_name", "")
                desc = repo.get("description", "") or ""
                topics = ",".join(repo.get("topics", []))

                articles.append({
                    "external_id": str(repo.get("id", "")),
                    "title": title,
                    "url": repo.get("html_url", ""),
                    "source": "GitHub",
                    "source_icon": "💻",
                    "category": categorize_article(title, desc, tags=topics),
                    "summary": desc[:400],
                    "author": repo.get("owner", {}).get("login", ""),
                    "published_at": repo.get("updated_at", ""),
                    "points": repo.get("stargazers_count", 0),
                    "comment_count": repo.get("forks_count", 0),
                    "tags": f"github,{topics}",
                })
        except Exception as e:
            logger.warning(f"GitHub query '{query}' failed: {e}")

    return articles


async def fetch_devto(client: httpx.AsyncClient) -> list[dict]:
    """Fetch AI articles from Dev.to."""
    articles = []

    for tag in DEVTO_TAGS:
        try:
            url = f"{DEVTO_ARTICLES}?tag={tag}&per_page=15"
            resp = await client.get(url, timeout=10)
            if resp.status_code != 200:
                continue
            data = resp.json()

            for post in data:
                title = post.get("title", "")
                desc = post.get("description", "") or ""
                post_tags = ",".join(post.get("tag_list", []))

                articles.append({
                    "external_id": str(post.get("id", "")),
                    "title": title,
                    "url": post.get("url", ""),
                    "source": "Dev.to",
                    "source_icon": "📝",
                    "category": categorize_article(title, desc, tags=post_tags),
                    "summary": desc[:400],
                    "author": post.get("user", {}).get("name", ""),
                    "published_at": post.get("published_at", ""),
                    "points": post.get("positive_reactions_count", 0),
                    "comment_count": post.get("comments_count", 0),
                    "tags": f"devto,{post_tags}",
                    "difficulty": _infer_difficulty(title, desc, post_tags),
                })
        except Exception as e:
            logger.warning(f"Dev.to tag '{tag}' failed: {e}")

    return articles


async def fetch_arxiv(client: httpx.AsyncClient) -> list[dict]:
    """Fetch AI papers from ArXiv."""
    articles = []

    for query, default_category in ARXIV_QUERIES:
        try:
            url = f"{ARXIV_API}?search_query={query}&max_results=10&sortBy=submittedDate&sortOrder=descending"
            resp = await client.get(url, timeout=15)
            if resp.status_code != 200:
                continue

            # Parse ArXiv Atom XML
            text = resp.text
            entries = text.split("<entry>")[1:] if "<entry>" in text else []
            if not entries:
                entries = text.split("<entry>")

            for entry_str in entries:
                if "<title>" not in entry_str:
                    continue

                title = _extract_xml(entry_str, "title")
                summary = _extract_xml(entry_str, "summary")
                arxiv_id = _extract_xml(entry_str, "id")
                published = _extract_xml(entry_str, "published")
                authors = ",".join(re.findall(r"<name>(.*?)</name>", entry_str))

                articles.append({
                    "external_id": arxiv_id,
                    "title": title.strip().replace("\n", " "),
                    "url": arxiv_id,
                    "source": "ArXiv",
                    "source_icon": "📄",
                    "category": categorize_article(title, summary),
                    "summary": summary.strip().replace("\n", " ")[:400],
                    "author": authors,
                    "published_at": published,
                    "points": 0,
                    "comment_count": 0,
                    "tags": f"arxiv,{query}",
                })
        except Exception as e:
            logger.warning(f"ArXiv query '{query}' failed: {e}")

    return articles


def _extract_xml(text: str, tag: str) -> str:
    match = re.search(f"<{tag}[^>]*>(.*?)</{tag}>", text, re.DOTALL)
    return match.group(1) if match else ""


def _infer_difficulty(title: str, desc: str, tags: str) -> str:
    text = (title + " " + desc + " " + tags).lower()
    if any(w in text for w in ["beginner", "introduction", "getting started", "101", "basics", "first"]):
        return "beginner"
    if any(w in text for w in ["advanced", "deep dive", "expert", "production", "internals", "optimization"]):
        return "advanced"
    return "intermediate"


async def fetch_all_sources(force: bool = False) -> dict:
    """Fetch from all sources in parallel. Returns summary dict."""
    from database import insert_article, log_fetch, should_fetch, prune_old_articles

    results = {"total_new": 0, "sources": {}}

    async with httpx.AsyncClient(timeout=20) as client:
        tasks = []
        source_names = []

        for fetcher, name in [
            (fetch_hackernews, "hackernews"),
            (fetch_reddit, "reddit"),
            (fetch_github, "github"),
            (fetch_devto, "devto"),
            (fetch_arxiv, "arxiv"),
        ]:
            if force or should_fetch(name, CACHE_TTL_MINUTES):
                tasks.append(fetcher(client))
                source_names.append(name)
            else:
                results["sources"][name] = "skipped (cached)"

        if not tasks:
            results["sources"] = {n: "skipped (cached)" for n in source_names}
            return results

        fetched = await asyncio.gather(*tasks, return_exceptions=True)

    for name, articles in zip(source_names, fetched):
        if isinstance(articles, Exception):
            log_fetch(name, "error", error=str(articles))
            results["sources"][name] = f"error: {articles}"
            continue

        inserted = 0
        for art in articles:
            if insert_article(art):
                inserted += 1

        log_fetch(name, "success", count=inserted)
        results["sources"][name] = f"{inserted} new"
        results["total_new"] += inserted

    prune_old_articles()
    return results
