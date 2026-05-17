"""Creative inspiration page with visual-focused layout."""

import streamlit as st
from database import get_articles, get_all_sources, get_category_counts
from config import ARTICLES_PER_PAGE


def show():
    st.markdown("## ✨ Creative Inspiration")
    st.caption("AI art, design, generative creativity — fuel your aesthetic sense and creative ideas.")

    counts = get_category_counts()
    total = counts.get("creative", 0)
    st.caption(f"{total} inspirations")

    # Filters
    global_q = st.session_state.get("global_search", "")
    filt_cols = st.columns([2, 1, 1])
    with filt_cols[0]:
        search = st.text_input("Search creative content", key="cr_search", value=global_q, placeholder="e.g. art, design, music, photography...")
    with filt_cols[1]:
        sources = ["All"] + get_all_sources()
        source_filter = st.selectbox("Source", sources, key="cr_source")
    with filt_cols[2]:
        sort = st.selectbox("Sort", ["Popular", "Latest"], key="cr_sort")

    if "creative_page" not in st.session_state:
        st.session_state.creative_page = 0

    sort_map = {"Latest": "latest", "Popular": "popular"}
    offset = st.session_state.creative_page * ARTICLES_PER_PAGE

    articles = get_articles(
        category="creative",
        source="" if source_filter == "All" else source_filter,
        search=search,
        sort=sort_map[sort],
        offset=offset,
        limit=ARTICLES_PER_PAGE,
    )

    if not articles:
        st.info("No creative content found. Check back after fetching live content!")
        # Show inspirational quote
        st.markdown("""
        <div style="text-align:center;padding:3rem 0;">
            <p style="font-size:1.5rem;color:#9090A0;font-style:italic;">"Creativity is intelligence having fun."</p>
            <p style="color:#6366F1;">— Albert Einstein</p>
        </div>
        """, unsafe_allow_html=True)
        return

    # Creative cards in larger 2-column grid for visual emphasis
    for i in range(0, len(articles), 2):
        row = articles[i:i + 2]
        cols = st.columns(2)
        for j, (col, article) in enumerate(zip(cols, row)):
            with col:
                title = article.get("title", "Untitled")
                source = article.get("source", "Unknown")
                source_icon = article.get("source_icon", "✨")
                summary = article.get("summary", "")[:200]
                points = article.get("points", 0)
                comments = article.get("comment_count", 0)
                tags = article.get("tags", "")

                tag_html = ""
                if tags:
                    tag_list = tags.split(",")[:3]
                    tag_html = "".join(f'<span class="tag">{t.strip()}</span>' for t in tag_list)

                st.markdown(f"""
                <div class="article-card creative" style="padding: 2rem;">
                    <div class="source-row">
                        <span style="font-size:1.2rem;">{source_icon}</span>
                        <span class="source-badge">{source}</span>
                        <span style="margin-left:auto;font-size:0.8rem;">⭐ {points}</span>
                    </div>
                    <div class="title" style="font-size:1.2rem;margin:0.8rem 0;">{title}</div>
                    <div class="summary">{summary}</div>
                    <div class="detail-tags" style="margin-top:1rem;">{tag_html}</div>
                    <div class="stats-row" style="margin-top:1rem;">
                        <span>💬 {comments}</span>
                        <span style="margin-left:auto;">✨ Explore</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                btn_key = f"cr_detail_{article.get('id', i)}"
                if st.button("✨ View Inspiration", key=btn_key, use_container_width=True):
                    st.session_state.selected_article = article
                    st.session_state.show_detail = True
                    st.rerun()

    # Pagination
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        btn_cols = st.columns(3)
        with btn_cols[0]:
            if st.button("← Previous", disabled=st.session_state.creative_page == 0, key="cr_prev", use_container_width=True):
                st.session_state.creative_page = max(0, st.session_state.creative_page - 1)
                st.rerun()
        with btn_cols[1]:
            st.caption(f"Page {st.session_state.creative_page + 1}")
        with btn_cols[2]:
            has_more = len(articles) == ARTICLES_PER_PAGE
            if st.button("Next →", disabled=not has_more, key="cr_next", use_container_width=True):
                st.session_state.creative_page += 1
                st.rerun()
