"""AI Frontier News - Main entry point."""

import streamlit as st
from database import init_db

# Page config must be first Streamlit call
st.set_page_config(
    page_title="AI Frontier News",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

from ui.theme import inject_theme
from ui.pages import home, news, vibecoding, tutorials, creative, detail


def main():
    # Initialize database on first run
    if "db_initialized" not in st.session_state:
        init_db()
        st.session_state.db_initialized = True

    # Inject custom CSS
    inject_theme()

    # Sidebar navigation
    with st.sidebar:
        st.markdown("## 🚀 AI Frontier")
        st.markdown("*Your daily AI intelligence*")
        st.markdown("---")

        page = st.radio(
            "Navigate",
            ["🏠 Home", "📰 AI News", "🎨 Vibecoding", "📖 Quick Learn", "✨ Creative"],
            label_visibility="collapsed",
        )

        st.markdown("---")

        # Search
        st.text_input("🔍 Search", key="global_search", placeholder="Search articles...")

        # Stats
        from database import get_category_counts
        counts = get_category_counts()
        total = sum(counts.values())
        if total > 0:
            st.caption(f"📚 {total} articles indexed")
            for cat_slug, cat_data in {
                "news": "📰", "vibecoding": "🎨", "tutorials": "📖", "creative": "✨"
            }.items():
                cnt = counts.get(cat_slug, 0)
                st.caption(f"{cat_data} {cnt}")

        st.markdown("---")
        if st.button("🔄 Refresh Content", use_container_width=True):
            with st.spinner("Fetching latest content..."):
                try:
                    from fetcher import fetch_all_sources
                    import asyncio
                    result = asyncio.run(fetch_all_sources())
                    st.success(f"✅ {result['total_new']} new articles")
                except Exception as e:
                    st.warning(f"Fetch note: {e}. Sample data still available.")
            st.rerun()

    # Detail view takes priority if an article is selected
    if st.session_state.get("show_detail") and st.session_state.get("selected_article"):
        detail.show()
    elif page == "🏠 Home":
        home.show()
    elif page == "📰 AI News":
        news.show()
    elif page == "🎨 Vibecoding":
        vibecoding.show()
    elif page == "📖 Quick Learn":
        tutorials.show()
    elif page == "✨ Creative":
        creative.show()


if __name__ == "__main__":
    main()
