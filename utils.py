"""Text truncation, date formatting, keyword utilities."""

import re
from datetime import datetime
from config import AI_KEYWORDS


def truncate(text: str, max_chars: int = 180) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "…"


def format_date(dt) -> str:
    if not dt:
        return ""
    if isinstance(dt, str):
        try:
            dt = datetime.fromisoformat(dt.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return dt[:10] if len(dt) >= 10 else dt
    return dt.strftime("%b %d, %Y")


def extract_keywords(text: str) -> list[str]:
    text_lower = text.lower()
    return sorted(set(kw for kw in AI_KEYWORDS if kw in text_lower))


def assign_difficulty(title: str, summary: str) -> str:
    text = (title + " " + summary).lower()
    if any(w in text for w in ["beginner", "入门", "introduction", "101", "basics", "fundamental", "getting started", "scratch"]):
        return "beginner"
    if any(w in text for w in ["advanced", "deep dive", "expert", "optimization", "production", "scaling", "internals"]):
        return "advanced"
    return "intermediate"


def estimated_read_time(text: str) -> str:
    words = len(text.split())
    minutes = max(1, words // 200)
    if minutes <= 5:
        return "Quick"
    if minutes <= 15:
        return "Medium"
    return "Deep dive"
