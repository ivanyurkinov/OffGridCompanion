import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resilience.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS guides (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module TEXT NOT NULL,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            symptoms TEXT NOT NULL,
            tools_required TEXT NOT NULL,
            safety_warnings TEXT NOT NULL,
            procedure TEXT NOT NULL,
            diagram TEXT,
            source TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE VIRTUAL TABLE IF NOT EXISTS guides_fts USING fts5(
            module, category, title, symptoms, procedure,
            content='guides',
            content_rowid='id'
        )
    """)
    cur.execute("""
        CREATE TRIGGER IF NOT EXISTS guides_ai AFTER INSERT ON guides BEGIN
            INSERT INTO guides_fts(rowid, module, category, title, symptoms, procedure)
            VALUES (new.id, new.module, new.category, new.title, new.symptoms, new.procedure);
        END;
    """)
    cur.execute("""
        CREATE TRIGGER IF NOT EXISTS guides_ad AFTER DELETE ON guides BEGIN
            INSERT INTO guides_fts(guides_fts, rowid, module, category, title, symptoms, procedure)
            VALUES ('delete', old.id, old.module, old.category, old.title, old.symptoms, old.procedure);
        END;
    """)
    conn.commit()
    conn.close()

def search_guides(query, module_filter=None):
    conn = get_connection()
    cur = conn.cursor()
    clean_q = " ".join(w + "*" for w in query.strip().split() if w.isalnum())
    if not clean_q:
        if module_filter:
            cur.execute("SELECT * FROM guides WHERE module = ? ORDER BY category, title", (module_filter,))
        else:
            cur.execute("SELECT * FROM guides ORDER BY module, category, title")
        rows = cur.fetchall()
        conn.close()
        return rows

    if module_filter:
        cur.execute("""
            SELECT g.* FROM guides g
            JOIN guides_fts f ON g.id = f.rowid
            WHERE guides_fts MATCH ? AND g.module = ?
            ORDER BY rank
        """, (clean_q, module_filter))
    else:
        cur.execute("""
            SELECT g.* FROM guides g
            JOIN guides_fts f ON g.id = f.rowid
            WHERE guides_fts MATCH ?
            ORDER BY rank
        """, (clean_q,))
    rows = cur.fetchall()
    conn.close()
    return rows
