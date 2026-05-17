"""Vibecoding projects gallery page."""

import streamlit as st
from database import get_articles, get_all_sources, get_category_counts
from ui.components import article_card, render_card_grid
from config import ARTICLES_PER_PAGE


def show():
    st.markdown("## 🎨 Vibecoding Gallery")
    st.caption("Showcasing impressive vibe-coding projects from the community — get inspired by what others build with AI.")

    counts = get_category_counts()
    total = counts.get("vibecoding", 0)
    st.caption(f"{total} projects")

    # Filters
    global_q = st.session_state.get("global_search", "")
    filt_cols = st.columns([2, 1, 1])
    with filt_cols[0]:
        search = st.text_input("Search projects", key="vibe_search", value=global_q, placeholder="e.g. claude code, web app, game...")
    with filt_cols[1]:
        sources = ["All"] + [s for s in get_all_sources() if s in ("GitHub", "X / Twitter", "Reddit", "Dev.to")]
        source_filter = st.selectbox("Source", sources, key="vibe_source")
    with filt_cols[2]:
        sort = st.selectbox("Sort", ["Popular", "Latest", "Most Discussed"], key="vibe_sort")

    if "vibe_page" not in st.session_state:
        st.session_state.vibe_page = 0

    sort_map = {"Latest": "latest", "Popular": "popular", "Most Discussed": "discussed"}
    offset = st.session_state.vibe_page * ARTICLES_PER_PAGE

    articles = get_articles(
        category="vibecoding",
        source="" if source_filter == "All" else source_filter,
        search=search,
        sort=sort_map[sort],
        offset=offset,
        limit=ARTICLES_PER_PAGE,
    )

    if not articles:
        st.info("No vibecoding projects found. Check back after fetching live content!")
        return

    # Vibecoding cards with star count emphasis
    for i in range(0, len(articles), 3):
        row = articles[i:i + 3]
        cols = st.columns(3)
        for j, (col, article) in enumerate(zip(cols, row)):
            with col:
                stars = article.get("points", 0)
                star_label = f"⭐ {stars}" if stars > 0 else ""
                st.markdown(f"""
                <div class="article-card vibecoding">
                    <div class="source-row">
                        <span>{article.get('source_icon', '💻')}</span>
                        <span class="source-badge">{article.get('source', 'Unknown')}</span>
                        <span style="margin-left: auto; color: #FBBF24; font-weight: 600;">{star_label}</span>
                    </div>
                    <div class="title">{article.get('title', 'Untitled')}</div>
                    <div class="summary">{article.get('summary', '')[:150]}</div>
                    <div class="stats-row">
                        <span>💬 {article.get('comment_count', 0)}</span>
                        <span style="margin-left: auto;">🔗 View Project</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                btn_key = f"vibe_detail_{article.get('id', i)}"
                if st.button("📖 View Details", key=btn_key, use_container_width=True):
                    st.session_state.selected_article = article
                    st.session_state.show_detail = True
                    st.rerun()

    # Pagination
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        btn_cols = st.columns(3)
        with btn_cols[0]:
            if st.button("← Previous", disabled=st.session_state.vibe_page == 0, key="vibe_prev", use_container_width=True):
                st.session_state.vibe_page = max(0, st.session_state.vibe_page - 1)
                st.rerun()
        with btn_cols[1]:
            st.caption(f"Page {st.session_state.vibe_page + 1}")
        with btn_cols[2]:
            has_more = len(articles) == ARTICLES_PER_PAGE
            if st.button("Next →", disabled=not has_more, key="vibe_next", use_container_width=True):
                st.session_state.vibe_page += 1
                st.rerun()
