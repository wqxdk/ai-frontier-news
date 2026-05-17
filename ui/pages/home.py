"""Home page: hero, category quick-nav, featured cards, latest per category."""

import streamlit as st
from database import get_articles, get_category_counts
from sample_data import ARTICLES as SAMPLE_ARTICLES
from ui.components import article_card, category_badge, render_card_grid, section_header
from config import CATEGORIES


def _seed_sample_data():
    """Ensure sample data exists in DB if empty."""
    from database import insert_article, get_category_counts
    counts = get_category_counts()
    if sum(counts.values()) == 0:
        for art in SAMPLE_ARTICLES:
            insert_article(art)


def show():
    _seed_sample_data()

    # ── Hero ─────────────────────────────────────────────
    st.markdown("""
    <div class="hero">
        <h1>🚀 AI Frontier News</h1>
        <p>Your daily dose of AI innovation — curated news, vibe-coding showcases, hands-on tutorials, and creative inspiration.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Category Quick-Nav ──────────────────────────────
    counts = get_category_counts()
    total = sum(counts.values())

    cats = st.columns(4)
    for idx, (slug, cat_info) in enumerate(CATEGORIES.items()):
        cnt = counts.get(slug, 0)
        with cats[idx]:
            st.markdown(f"""
            <div class="cat-nav-card">
                <div class="icon">{cat_info['icon']}</div>
                <div class="label">{cat_info['name']}</div>
                <div style="font-size:0.8rem;color:#9090A0;">{cat_info['name_cn']}</div>
                <div class="count">{cnt} articles</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if total == 0:
        st.warning("No content yet. Sample data will be loaded. Click 'Refresh Content' in the sidebar to fetch live news.")
        return

    # ── Featured / Trending ─────────────────────────────
    section_header("🔥 Trending Now", badge="")
    featured = get_articles(featured_only=True, sort="popular", limit=4)
    if not featured:
        featured = get_articles(sort="popular", limit=4)
    render_card_grid(featured, cols_per_row=4, base_key="ft")

    # ── Latest News ─────────────────────────────────────
    st.markdown("---")
    section_header("Latest AI News", badge="📰")
    latest_news = get_articles(category="news", sort="latest", limit=4)
    render_card_grid(latest_news, cols_per_row=4, base_key="nw")

    # ── Vibecoding Spotlight ────────────────────────────
    st.markdown("---")
    section_header("Vibecoding Spotlight", badge="🎨")
    vibe_projects = get_articles(category="vibecoding", sort="popular", limit=4)
    render_card_grid(vibe_projects, cols_per_row=4, base_key="vb")

    # ── Quick Learn ─────────────────────────────────────
    st.markdown("---")
    section_header("Quick Learn", badge="📖")
    tutorials = get_articles(category="tutorials", sort="latest", limit=4)
    render_card_grid(tutorials, cols_per_row=4, base_key="tu")

    # ── Creative ────────────────────────────────────────
    st.markdown("---")
    section_header("Creative Inspiration", badge="✨")
    creative = get_articles(category="creative", sort="popular", limit=4)
    render_card_grid(creative, cols_per_row=4, base_key="cr")
