"""Reusable card, badge, chip rendering components."""

import streamlit as st
from config import CATEGORIES
from utils import truncate


def article_card(article: dict) -> str:
    """Return styled HTML for an article card."""
    cat = article.get("category", "news")
    cat_info = CATEGORIES.get(cat, CATEGORIES["news"])
    title = article.get("title", "Untitled")
    source = article.get("source", "Unknown")
    source_icon = article.get("source_icon", "")
    summary = truncate(article.get("summary", ""), 160)
    points = article.get("points", 0)
    comments = article.get("comment_count", 0)
    difficulty = article.get("difficulty", "")
    published_at = article.get("published_at", "")

    difficulty_html = ""
    if difficulty:
        difficulty_html = f'<span class="diff-badge {difficulty}">{difficulty}</span>'

    time_str = ""
    if published_at:
        try:
            from datetime import datetime
            if isinstance(published_at, str):
                dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
                delta = datetime.now().replace(microsecond=0) - dt.replace(microsecond=0)
                if delta.days > 0:
                    time_str = f"{delta.days}d ago"
                elif delta.seconds > 3600:
                    time_str = f"{delta.seconds // 3600}h ago"
                elif delta.seconds > 60:
                    time_str = f"{delta.seconds // 60}m ago"
                else:
                    time_str = "just now"
        except (ValueError, TypeError):
            pass

    return f"""
    <div class="article-card {cat}">
        <div class="source-row">
            <span>{source_icon}</span>
            <span class="source-badge">{source}</span>
            {difficulty_html}
            <span style="margin-left: auto;">{time_str}</span>
        </div>
        <div class="title">{title}</div>
        <div class="summary">{summary}</div>
        <div class="stats-row">
            <span>⭐ {points}</span>
            <span>💬 {comments}</span>
            <span style="margin-left: auto;">🔗 View</span>
        </div>
    </div>
    """


def category_badge(category: str) -> str:
    cat_info = CATEGORIES.get(category, CATEGORIES["news"])
    return f'<span class="cat-chip {category}">{cat_info["icon"]} {cat_info["name_cn"]}</span>'


def render_card_grid(articles: list[dict], cols_per_row: int = 3, base_key: str = "card"):
    """Render a grid of article cards with click interactions."""
    if not articles:
        st.info("No articles found. Try refreshing or adjusting filters.")
        return

    rows = [articles[i:i + cols_per_row] for i in range(0, len(articles), cols_per_row)]
    for row_idx, row in enumerate(rows):
        cols = st.columns(cols_per_row)
        for col_idx, (col, article) in enumerate(zip(cols, row)):
            article_id = article.get("id", f"{row_idx}-{col_idx}")
            with col:
                st.markdown(article_card(article), unsafe_allow_html=True)
                btn_key = f"{base_key}_detail_{article_id}"
                if st.button("📖 Read", key=btn_key, use_container_width=True):
                    st.session_state.selected_article = article
                    st.session_state.show_detail = True
                    st.rerun()


def section_header(title: str, view_all_link: str = "", badge: str = ""):
    """Render a section header with optional 'View All' link."""
    cols = st.columns([3, 1])
    with cols[0]:
        st.markdown(f"## {badge} {title}")
    with cols[1]:
        if view_all_link:
            st.markdown(f"<div style='text-align:right;padding-top:0.8rem;'><a href='{view_all_link}' style='color:#6366F1;'>View All →</a></div>", unsafe_allow_html=True)
