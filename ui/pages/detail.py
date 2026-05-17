"""Article detail view: expanded content, bookmark, related articles."""

import streamlit as st
from database import get_article_by_id, get_related_articles, mark_read, toggle_bookmark
from ui.components import article_card, category_badge


def show():
    if "selected_article" not in st.session_state or not st.session_state.selected_article:
        st.info("Select an article to view details.")
        return

    article = st.session_state.selected_article
    article_id = article.get("id")

    # Mark as read
    if article_id:
        mark_read(article_id)

    # Back button
    if st.button("← Back to browsing", use_container_width=False):
        st.session_state.show_detail = False
        st.session_state.selected_article = None
        st.rerun()

    st.markdown("<div class='detail-container'>", unsafe_allow_html=True)

    # Category badge
    cat = article.get("category", "news")
    st.markdown(category_badge(cat), unsafe_allow_html=True)

    # Title
    st.markdown(f"# {article.get('title', 'Untitled')}")

    # Meta row
    source = article.get("source", "Unknown")
    source_icon = article.get("source_icon", "")
    author = article.get("author", "")
    points = article.get("points", 0)
    comments = article.get("comment_count", 0)
    published = article.get("published_at", "")

    meta_cols = st.columns([1, 1, 1, 1])
    with meta_cols[0]:
        st.caption(f"{source_icon} {source}")
    with meta_cols[1]:
        if author:
            st.caption(f"👤 {author}")
    with meta_cols[2]:
        st.caption(f"⭐ {points} points")
    with meta_cols[3]:
        st.caption(f"💬 {comments} comments")

    if published:
        try:
            from datetime import datetime
            if isinstance(published, str):
                dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
                st.caption(f"📅 {dt.strftime('%B %d, %Y at %H:%M')}")
        except (ValueError, TypeError):
            st.caption(f"📅 {published}")

    # Action buttons
    action_cols = st.columns([1, 1, 1, 2])
    with action_cols[0]:
        url = article.get("url", "")
        if url:
            st.markdown(f'<a href="{url}" target="_blank"><button style="width:100%;padding:0.5rem;border-radius:10px;border:none;background:#6366F1;color:white;font-weight:600;cursor:pointer;">🔗 Open Original</button></a>', unsafe_allow_html=True)
    with action_cols[1]:
        if article_id:
            if st.button("🔖 Bookmark" if not article.get("is_bookmarked") else "🔖 Saved", use_container_width=True):
                result = toggle_bookmark(article_id)
                if result is not None:
                    article["is_bookmarked"] = result
                    st.session_state.selected_article = article
                    st.rerun()
    with action_cols[2]:
        difficulty = article.get("difficulty", "")
        if difficulty:
            diff_emoji = {"beginner": "🌱", "intermediate": "🔧", "advanced": "⚡"}.get(difficulty, "")
            st.caption(f"{diff_emoji} {difficulty.capitalize()}")

    # Summary / description
    summary = article.get("summary", "")
    if summary:
        st.markdown(f'<div class="detail-summary">{summary}</div>', unsafe_allow_html=True)

    # Tags
    tags = article.get("tags", "")
    if tags:
        tag_list = tags.split(",")
        tag_html = "".join(f'<span class="tag">{t.strip()}</span>' for t in tag_list)
        st.markdown(f'<div class="detail-tags">{tag_html}</div>', unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    # Related articles
    if article_id and cat:
        st.markdown("---")
        st.markdown("### 📚 Related Articles")
        related = get_related_articles(article_id, cat, limit=4)
        if related:
            from ui.components import render_card_grid
            render_card_grid(related, cols_per_row=4, base_key="related")
        else:
            st.caption("No related articles yet.")

    # Source link as a big card
    if url:
        st.markdown("---")
        st.markdown(f"""
        <div style="text-align:center;padding:2rem;background:var(--surface);border-radius:14px;">
            <p style="font-size:1.1rem;color:var(--text-secondary);">Continue reading on {source}</p>
            <a href="{url}" target="_blank" style="display:inline-block;margin-top:0.5rem;padding:0.7rem 2rem;background:var(--accent);color:white;text-decoration:none;border-radius:10px;font-weight:600;">Open Full Article →</a>
        </div>
        """, unsafe_allow_html=True)
