"""
database.py
===========
Lightweight SQLite wrapper that stores every analysed comment
so the UI can show history & statistics.
"""

import os
import sqlite3
from datetime import datetime


class Database:
    """Manage a single  comments  table in an SQLite file."""

    def __init__(self, db_path=None):
        if db_path is None:
            project_root = os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )
            db_path = os.path.join(project_root, "data", "comments.db")

        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._create_table()

    # ── private helpers ──────────────────────
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row          # dict-like rows
        return conn

    def _create_table(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS comments (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    comment_text TEXT    NOT NULL,
                    is_toxic    INTEGER NOT NULL,
                    category    TEXT    NOT NULL,
                    confidence  REAL    NOT NULL,
                    timestamp   TEXT    NOT NULL,
                    status      TEXT    NOT NULL
                )
            """)
            conn.commit()

    # ── public API ───────────────────────────
    def add_comment(self, comment_text, is_toxic, category, confidence):
        """Insert a new row.  Returns the row id."""
        status = "removed" if is_toxic else "approved"
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with self._connect() as conn:
            cur = conn.execute(
                """INSERT INTO comments
                   (comment_text, is_toxic, category, confidence, timestamp, status)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (comment_text, int(is_toxic), category, confidence, ts, status),
            )
            conn.commit()
            return cur.lastrowid

    def get_comments(self, limit=50):
        """Return the most recent *limit* comments as a list of dicts."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM comments ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def get_stats(self):
        """Aggregate statistics across all stored comments."""
        with self._connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM comments").fetchone()[0]
            toxic = conn.execute(
                "SELECT COUNT(*) FROM comments WHERE is_toxic = 1"
            ).fetchone()[0]

            cats = conn.execute(
                "SELECT category, COUNT(*) as cnt FROM comments GROUP BY category"
            ).fetchall()

        safe = total - toxic
        return {
            "total_comments": total,
            "toxic_comments": toxic,
            "safe_comments": safe,
            "toxic_percentage": round(toxic / total * 100, 1) if total else 0,
            "category_breakdown": {r["category"]: r["cnt"] for r in cats},
        }