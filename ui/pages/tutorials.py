"""Quick-learn tutorials page with difficulty badges."""

import streamlit as st
from database import get_articles, get_all_sources, get_category_counts
from ui.components import article_card, render_card_grid
from config import ARTICLES_PER_PAGE


def show():
    st.markdown("## 📖 Quick Learn")
    st.caption("Hands-on AI projects and tutorials you can learn in hours — from beginner to advanced.")

    counts = get_category_counts()
    total = counts.get("tutorials", 0)
    st.caption(f"{total} tutorials")

    # Filters
    global_q = st.session_state.get("global_search", "")
    filt_cols = st.columns([1, 1, 1, 1])
    with filt_cols[0]:
        search = st.text_input("Search tutorials", key="tut_search", value=global_q, placeholder="e.g. RAG, fine-tuning...")
    with filt_cols[1]:
        difficulty = st.selectbox("Difficulty", ["All", "Beginner", "Intermediate", "Advanced"], key="tut_diff")
    with filt_cols[2]:
        sources = ["All"] + get_all_sources()
        source_filter = st.selectbox("Source", sources, key="tut_source")
    with filt_cols[3]:
        sort = st.selectbox("Sort", ["Latest", "Popular"], key="tut_sort")

    if "tut_page" not in st.session_state:
        st.session_state.tut_page = 0

    sort_map = {"Latest": "latest", "Popular": "popular"}
    offset = st.session_state.tut_page * ARTICLES_PER_PAGE

    articles = get_articles(
        category="tutorials",
        source="" if source_filter == "All" else source_filter,
        search=search,
        sort=sort_map[sort],
        offset=offset,
        limit=ARTICLES_PER_PAGE,
    )

    # Filter by difficulty in Python (not SQL) for flexibility
    if difficulty != "All":
        diff_map = {"Beginner": "beginner", "Intermediate": "intermediate", "Advanced": "advanced"}
        articles = [a for a in articles if a.get("difficulty", "") == diff_map[difficulty]]

    if not articles:
        st.info("No tutorials match your filters. Try broader criteria!")
        return

    # Tutorial cards with difficulty badge
    for i in range(0, len(articles), 3):
        row = articles[i:i + 3]
        cols = st.columns(3)
        for j, (col, article) in enumerate(zip(cols, row)):
            with col:
                diff = article.get("difficulty", "")
                diff_emoji = {"beginner": "🌱", "intermediate": "🔧", "advanced": "⚡"}.get(diff, "")
                diff_display = diff.capitalize() if diff else ""
                st.markdown(f"""
                <div class="article-card tutorials">
                    <div class="source-row">
                        <span>{article.get('source_icon', '📝')}</span>
                        <span class="source-badge">{article.get('source', 'Unknown')}</span>
                        {f'<span class="diff-badge {diff}">{diff_emoji} {diff_display}</span>' if diff else ''}
                    </div>
                    <div class="title">{article.get('title', 'Untitled')}</div>
                    <div class="summary">{article.get('summary', '')[:150]}</div>
                    <div class="stats-row">
                        <span>⭐ {article.get('points', 0)}</span>
                        <span>💬 {article.get('comment_count', 0)}</span>
                        <span style="margin-left: auto;">📖 Learn</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                btn_key = f"tut_detail_{article.get('id', i)}"
                if st.button("📖 Start Learning", key=btn_key, use_container_width=True):
                    st.session_state.selected_article = article
                    st.session_state.show_detail = True
                    st.rerun()

    # Pagination
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        btn_cols = st.columns(3)
        with btn_cols[0]:
            if st.button("← Previous", disabled=st.session_state.tut_page == 0, key="tut_prev", use_container_width=True):
                st.session_state.tut_page = max(0, st.session_state.tut_page - 1)
                st.rerun()
        with btn_cols[1]:
            st.caption(f"Page {st.session_state.tut_page + 1}")
        with btn_cols[2]:
            has_more = len(articles) == ARTICLES_PER_PAGE
            if st.button("Next →", disabled=not has_more, key="tut_next", use_container_width=True):
                st.session_state.tut_page += 1
                st.rerun()
