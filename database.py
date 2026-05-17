"""SQLite database: schema, CRUD, FTS, caching."""

import sqlite3
import os
from datetime import datetime
from typing import Optional
from config import CATEGORIES, MAX_ARTICLES_STORE

DB_PATH = os.path.join(os.path.dirname(__file__), "ai_news.db")


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY,
            slug TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            name_cn TEXT NOT NULL,
            color TEXT NOT NULL,
            icon TEXT NOT NULL,
            description TEXT
        );

        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            external_id TEXT,
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            source TEXT NOT NULL,
            source_icon TEXT DEFAULT '',
            category TEXT NOT NULL DEFAULT 'news',
            summary TEXT DEFAULT '',
            image_url TEXT,
            author TEXT DEFAULT '',
            published_at TIMESTAMP,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            points INTEGER DEFAULT 0,
            comment_count INTEGER DEFAULT 0,
            tags TEXT DEFAULT '',
            is_featured INTEGER DEFAULT 0,
            is_read INTEGER DEFAULT 0,
            is_bookmarked INTEGER DEFAULT 0,
            difficulty TEXT DEFAULT '',
            UNIQUE(url)
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS articles_fts USING fts5(
            title, summary, tags, content='articles'
        );

        CREATE TABLE IF NOT EXISTS fetch_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            status TEXT NOT NULL,
            articles_count INTEGER DEFAULT 0,
            error_message TEXT DEFAULT '',
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );
    """)

    # Seed categories
    for slug, cat in CATEGORIES.items():
        conn.execute(
            "INSERT OR IGNORE INTO categories (slug, name, name_cn, color, icon, description) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (slug, cat["name"], cat["name_cn"], cat["color"], cat["icon"], cat["description"]),
        )

    # Create FTS triggers
    conn.executescript("""
        CREATE TRIGGER IF NOT EXISTS articles_ai AFTER INSERT ON articles BEGIN
            INSERT INTO articles_fts(rowid, title, summary, tags)
            VALUES (new.rowid, new.title, new.summary, new.tags);
        END;

        CREATE TRIGGER IF NOT EXISTS articles_ad AFTER DELETE ON articles BEGIN
            INSERT INTO articles_fts(articles_fts, rowid, title, summary, tags)
            VALUES ('delete', old.rowid, old.title, old.summary, old.tags);
        END;

        CREATE TRIGGER IF NOT EXISTS articles_au AFTER UPDATE ON articles BEGIN
            INSERT INTO articles_fts(articles_fts, rowid, title, summary, tags)
            VALUES ('delete', old.rowid, old.title, old.summary, old.tags);
            INSERT INTO articles_fts(rowid, title, summary, tags)
            VALUES (new.rowid, new.title, new.summary, new.tags);
        END;
    """)

    conn.commit()
    conn.close()


def insert_article(article: dict) -> Optional[int]:
    """Insert or ignore article by URL. Returns row id if inserted, None if duplicate."""
    conn = get_db()
    try:
        cur = conn.execute(
            """INSERT OR IGNORE INTO articles
               (external_id, title, url, source, source_icon, category,
                summary, image_url, author, published_at, points,
                comment_count, tags, is_featured, difficulty)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                article.get("external_id", ""),
                article["title"],
                article["url"],
                article.get("source", ""),
                article.get("source_icon", ""),
                article.get("category", "news"),
                article.get("summary", ""),
                article.get("image_url"),
                article.get("author", ""),
                article.get("published_at"),
                article.get("points", 0),
                article.get("comment_count", 0),
                article.get("tags", ""),
                1 if article.get("is_featured") else 0,
                article.get("difficulty", ""),
            ),
        )
        conn.commit()
        return cur.lastrowid if cur.rowcount > 0 else None
    finally:
        conn.close()


def get_articles(
    category: str = "",
    source: str = "",
    search: str = "",
    sort: str = "latest",
    offset: int = 0,
    limit: int = 12,
    featured_only: bool = False,
) -> list[dict]:
    conn = get_db()
    try:
        query = "SELECT * FROM articles WHERE 1=1"
        params = []

        if category:
            query += " AND category = ?"
            params.append(category)
        if source:
            query += " AND source = ?"
            params.append(source)
        if search:
            fts_match = conn.execute(
                "SELECT rowid FROM articles_fts WHERE articles_fts MATCH ? ORDER BY rank LIMIT 100",
                (search,),
            ).fetchall()
            if fts_match:
                ids = [r[0] for r in fts_match]
                query += f" AND id IN ({','.join('?' * len(ids))})"
                params.extend(ids)
            else:
                return []
        if featured_only:
            query += " AND is_featured = 1"

        sort_map = {
            "latest": "published_at DESC",
            "popular": "points DESC",
            "discussed": "comment_count DESC",
            "oldest": "published_at ASC",
        }
        query += f" ORDER BY {sort_map.get(sort, 'published_at DESC')}"
        query += " LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_category_counts() -> dict:
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT category, COUNT(*) as cnt FROM articles GROUP BY category"
        ).fetchall()
        return {r["category"]: r["cnt"] for r in rows}
    finally:
        conn.close()


def get_article_by_id(article_id: int) -> Optional[dict]:
    conn = get_db()
    try:
        row = conn.execute("SELECT * FROM articles WHERE id = ?", (article_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def mark_read(article_id: int, read: bool = True):
    conn = get_db()
    try:
        conn.execute("UPDATE articles SET is_read = ? WHERE id = ?", (1 if read else 0, article_id))
        conn.commit()
    finally:
        conn.close()


def toggle_bookmark(article_id: int) -> Optional[bool]:
    conn = get_db()
    try:
        row = conn.execute("SELECT is_bookmarked FROM articles WHERE id = ?", (article_id,)).fetchone()
        if row is None:
            return None
        new_val = 0 if row["is_bookmarked"] else 1
        conn.execute("UPDATE articles SET is_bookmarked = ? WHERE id = ?", (new_val, article_id))
        conn.commit()
        return bool(new_val)
    finally:
        conn.close()


def get_related_articles(article_id: int, category: str, limit: int = 4) -> list[dict]:
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM articles WHERE category = ? AND id != ? ORDER BY published_at DESC LIMIT ?",
            (category, article_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_all_sources() -> list[str]:
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT DISTINCT source FROM articles WHERE source != '' ORDER BY source"
        ).fetchall()
        return [r["source"] for r in rows]
    finally:
        conn.close()


def log_fetch(source: str, status: str, count: int = 0, error: str = ""):
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO fetch_log (source, status, articles_count, error_message) VALUES (?, ?, ?, ?)",
            (source, status, count, error),
        )
        conn.commit()
    finally:
        conn.close()


def should_fetch(source: str, ttl_minutes: int = 30) -> bool:
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT fetched_at FROM fetch_log WHERE source = ? AND status = 'success' ORDER BY fetched_at DESC LIMIT 1",
            (source,),
        ).fetchone()
        if not row:
            return True
        last_fetch = datetime.fromisoformat(row["fetched_at"])
        return (datetime.now() - last_fetch).total_seconds() > ttl_minutes * 60
    finally:
        conn.close()


def prune_old_articles(keep: int = MAX_ARTICLES_STORE):
    conn = get_db()
    try:
        count_row = conn.execute("SELECT COUNT(*) as cnt FROM articles").fetchone()
        if count_row and count_row["cnt"] > keep:
            conn.execute(
                "DELETE FROM articles WHERE id NOT IN "
                "(SELECT id FROM articles ORDER BY published_at DESC LIMIT ?)",
                (keep,),
            )
            conn.commit()
    finally:
        conn.close()
