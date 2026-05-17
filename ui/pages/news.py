"""AI News category page with filters and pagination."""

import streamlit as st
from database import get_articles, get_all_sources, get_category_counts
from ui.components import article_card, render_card_grid
from config import ARTICLES_PER_PAGE


def show():
    st.markdown("## 📰 AI News")
    st.caption("Latest AI industry news, breakthroughs, and technology trends.")

    counts = get_category_counts()
    total = counts.get("news", 0)
    st.caption(f"{total} articles")

    # Use global search if set
    global_q = st.session_state.get("global_search", "")
    filt_cols = st.columns([2, 1, 1])
    with filt_cols[0]:
        search = st.text_input("Search news", key="news_search", value=global_q, placeholder="e.g. GPT, Claude, regulation...")
    with filt_cols[1]:
        sources = ["All"] + get_all_sources()
        source_filter = st.selectbox("Source", sources, key="news_source")
    with filt_cols[2]:
        sort = st.selectbox("Sort", ["Latest", "Popular", "Most Discussed"], key="news_sort")

    # Pagination state
    if "news_page" not in st.session_state:
        st.session_state.news_page = 0

    sort_map = {"Latest": "latest", "Popular": "popular", "Most Discussed": "discussed"}
    offset = st.session_state.news_page * ARTICLES_PER_PAGE

    articles = get_articles(
        category="news",
        source="" if source_filter == "All" else source_filter,
        search=search,
        sort=sort_map[sort],
        offset=offset,
        limit=ARTICLES_PER_PAGE,
    )

    if not articles:
        st.info("No news articles match your filters.")
        if st.button("Clear Filters", key="clear_news"):
            st.session_state.news_search = ""
            st.session_state.news_source = "All"
            st.session_state.news_page = 0
            st.rerun()
        return

    render_card_grid(articles, cols_per_row=3, base_key="news")

    # Pagination controls
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        btn_cols = st.columns(3)
        with btn_cols[0]:
            if st.button("← Previous", disabled=st.session_state.news_page == 0, use_container_width=True):
                st.session_state.news_page = max(0, st.session_state.news_page - 1)
                st.rerun()
        with btn_cols[1]:
            st.caption(f"Page {st.session_state.news_page + 1}")
        with btn_cols[2]:
            has_more = len(articles) == ARTICLES_PER_PAGE
            if st.button("Next →", disabled=not has_more, use_container_width=True):
                st.session_state.news_page += 1
                st.rerun()
