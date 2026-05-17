"""Custom CSS injection for the magazine/card aesthetic."""

import streamlit as st


def inject_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    :root {
        --bg: #0F0F14;
        --surface: #1A1A24;
        --surface-hover: #22222F;
        --border: #2A2A3A;
        --text: #E4E4E8;
        --text-secondary: #9090A0;
        --accent: #6366F1;
        --news-color: #3B82F6;
        --vibe-color: #8B5CF6;
        --learn-color: #10B981;
        --creative-color: #F97316;
    }

    /* Override Streamlit defaults */
    .stApp {
        background: var(--bg);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Microsoft YaHei', sans-serif;
    }

    .stMarkdown {
        color: var(--text);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: var(--surface);
        border-right: 1px solid var(--border);
    }
    section[data-testid="stSidebar"] .stMarkdown {
        color: var(--text);
    }

    /* Custom card */
    .article-card {
        background: linear-gradient(145deg, #1A1A24, #1E1E2C);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 1.4rem;
        height: 100%;
        transition: all 0.25s ease;
        position: relative;
        overflow: hidden;
        cursor: pointer;
    }
    .article-card:hover {
        transform: translateY(-2px);
        border-color: #4A4A60;
        box-shadow: 0 8px 32px rgba(99, 102, 241, 0.12);
    }
    .article-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0;
        width: 4px;
        height: 100%;
    }
    .article-card.news::before { background: var(--news-color); }
    .article-card.vibecoding::before { background: var(--vibe-color); }
    .article-card.tutorials::before { background: var(--learn-color); }
    .article-card.creative::before { background: var(--creative-color); }

    .article-card .source-row {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.6rem;
        font-size: 0.8rem;
        color: var(--text-secondary);
    }
    .article-card .source-badge {
        background: rgba(99, 102, 241, 0.15);
        color: #A5B4FC;
        padding: 2px 8px;
        border-radius: 6px;
        font-weight: 500;
        font-size: 0.75rem;
    }
    .article-card .title {
        font-size: 1.05rem;
        font-weight: 650;
        color: var(--text);
        line-height: 1.4;
        margin-bottom: 0.5rem;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    .article-card .summary {
        font-size: 0.85rem;
        color: var(--text-secondary);
        line-height: 1.5;
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    .article-card .stats-row {
        display: flex;
        gap: 1rem;
        margin-top: 0.8rem;
        font-size: 0.8rem;
        color: var(--text-secondary);
    }
    .article-card .stats-row span {
        display: flex;
        align-items: center;
        gap: 0.3rem;
    }

    /* Category chip */
    .cat-chip {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
    }
    .cat-chip.news { background: rgba(59,130,246,0.15); color: #60A5FA; }
    .cat-chip.vibecoding { background: rgba(139,92,246,0.15); color: #A78BFA; }
    .cat-chip.tutorials { background: rgba(16,185,129,0.15); color: #34D399; }
    .cat-chip.creative { background: rgba(249,115,22,0.15); color: #FB923C; }

    /* Difficulty badge */
    .diff-badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .diff-badge.beginner { background: rgba(16,185,129,0.15); color: #34D399; }
    .diff-badge.intermediate { background: rgba(251,191,36,0.15); color: #FBBF24; }
    .diff-badge.advanced { background: rgba(239,68,68,0.15); color: #F87171; }

    /* Hero section */
    .hero {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 50%, #EC4899 100%);
        border-radius: 20px;
        padding: 2.5rem 3rem;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
    }
    .hero::after {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 400px;
        height: 400px;
        background: rgba(255,255,255,0.05);
        border-radius: 50%;
    }
    .hero h1 {
        font-size: 2.5rem;
        font-weight: 800;
        color: white;
        margin: 0;
        position: relative;
        z-index: 1;
    }
    .hero p {
        font-size: 1.1rem;
        color: rgba(255,255,255,0.85);
        margin-top: 0.5rem;
        position: relative;
        z-index: 1;
    }

    /* Category nav card */
    .cat-nav-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.25s;
        cursor: pointer;
    }
    .cat-nav-card:hover {
        border-color: var(--accent);
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15);
    }
    .cat-nav-card .icon { font-size: 2rem; }
    .cat-nav-card .label { font-weight: 600; color: var(--text); margin-top: 0.5rem; }
    .cat-nav-card .count { font-size: 0.8rem; color: var(--text-secondary); }

    /* Search highlight */
    .search-highlight { background: rgba(99,102,241,0.3); padding: 0 2px; border-radius: 2px; }

    /* Section header */
    .section-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin: 2rem 0 1rem;
    }
    .section-header h2 {
        font-size: 1.5rem;
        font-weight: 700;
        color: var(--text);
    }

    /* Detail view */
    .detail-container {
        max-width: 800px;
        margin: 0 auto;
    }
    .detail-container h1 {
        font-size: 2rem;
        font-weight: 750;
        color: var(--text);
        line-height: 1.3;
    }
    .detail-meta {
        display: flex;
        gap: 1.5rem;
        color: var(--text-secondary);
        font-size: 0.9rem;
        margin: 1rem 0;
    }
    .detail-summary {
        font-size: 1.1rem;
        line-height: 1.8;
        color: #C0C0D0;
        margin: 1.5rem 0;
        padding: 1.5rem;
        background: var(--surface);
        border-radius: 12px;
        border-left: 3px solid var(--accent);
    }
    .detail-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin: 1rem 0;
    }
    .detail-tags .tag {
        background: var(--surface);
        color: var(--text-secondary);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
    }

    /* Streamlit overrides */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
    }
    div[data-testid="stRadio"] > div {
        gap: 0.3rem;
    }
    div[data-testid="stRadio"] label {
        padding: 0.6rem 1rem;
        border-radius: 10px;
        transition: all 0.2s;
        font-weight: 500;
    }
    div[data-testid="stRadio"] label:hover {
        background: rgba(99, 102, 241, 0.08);
    }
    hr {
        border-color: var(--border);
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: var(--bg); }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #4A4A60; }
    </style>
    """, unsafe_allow_html=True)
