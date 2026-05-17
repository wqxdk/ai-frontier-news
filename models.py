"""Data models for articles, categories, and fetch logs."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Category:
    id: int
    slug: str
    name: str
    name_cn: str
    color: str
    icon: str
    description: str
    article_count: int = 0


@dataclass
class Article:
    id: Optional[int] = None
    external_id: Optional[str] = None
    title: str = ""
    url: str = ""
    source: str = ""
    source_icon: str = ""
    category: str = "news"
    summary: str = ""
    image_url: Optional[str] = None
    author: str = ""
    published_at: Optional[datetime] = None
    fetched_at: Optional[datetime] = None
    points: int = 0
    comment_count: int = 0
    tags: str = ""
    is_featured: bool = False
    is_read: bool = False
    is_bookmarked: bool = False
    difficulty: str = ""  # beginner/intermediate/advanced for tutorials

    @property
    def relative_time(self) -> str:
        if not self.published_at:
            return ""
        delta = datetime.now() - self.published_at
        if delta.days > 365:
            return f"{delta.days // 365}y ago"
        if delta.days > 30:
            return f"{delta.days // 30}mo ago"
        if delta.days > 0:
            return f"{delta.days}d ago"
        if delta.seconds > 3600:
            return f"{delta.seconds // 3600}h ago"
        if delta.seconds > 60:
            return f"{delta.seconds // 60}m ago"
        return "just now"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "source": self.source,
            "category": self.category,
            "summary": self.summary,
            "author": self.author,
            "published_at": str(self.published_at) if self.published_at else "",
            "points": self.points,
            "comment_count": self.comment_count,
            "tags": self.tags,
            "is_featured": self.is_featured,
            "is_read": self.is_read,
            "is_bookmarked": self.is_bookmarked,
            "difficulty": self.difficulty,
        }

    @staticmethod
    def from_row(row: tuple) -> "Article":
        cols = [
            "id", "external_id", "title", "url", "source", "source_icon",
            "category", "summary", "image_url", "author", "published_at",
            "fetched_at", "points", "comment_count", "tags",
            "is_featured", "is_read", "is_bookmarked", "difficulty",
        ]
        d = dict(zip(cols, row))
        for date_field in ("published_at", "fetched_at"):
            if d.get(date_field) and isinstance(d[date_field], str):
                try:
                    d[date_field] = datetime.fromisoformat(d[date_field])
                except (ValueError, TypeError):
                    d[date_field] = None
        d["is_featured"] = bool(d.get("is_featured", 0))
        d["is_read"] = bool(d.get("is_read", 0))
        d["is_bookmarked"] = bool(d.get("is_bookmarked", 0))
        d["difficulty"] = d.get("difficulty", "") or ""
        return Article(**d)


@dataclass
class FetchLog:
    id: Optional[int] = None
    source: str = ""
    status: str = ""
    articles_count: int = 0
    error_message: str = ""
    fetched_at: Optional[datetime] = None
