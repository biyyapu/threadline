"""
db.py
-----
Tiny persistence layer. SQLite, zero external services, zero config --
deletes the friction of "set up postgres before you can even try this."
"""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "threadline.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS knowledge_cards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_name TEXT NOT NULL,
    raw_text TEXT NOT NULL,
    requirements TEXT NOT NULL,
    action_items TEXT NOT NULL,
    kpis TEXT NOT NULL,
    stakeholders TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.execute(SCHEMA)


def insert_card(source_name: str, raw_text: str, result) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO knowledge_cards
               (source_name, raw_text, requirements, action_items, kpis, stakeholders)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                source_name,
                raw_text,
                json.dumps(result.requirements),
                json.dumps(result.action_items),
                json.dumps(result.kpis),
                json.dumps(result.stakeholders),
            ),
        )
        return cur.lastrowid


def _row_to_dict(row) -> dict:
    return {
        "id": row["id"],
        "source_name": row["source_name"],
        "raw_text": row["raw_text"],
        "requirements": json.loads(row["requirements"]),
        "action_items": json.loads(row["action_items"]),
        "kpis": json.loads(row["kpis"]),
        "stakeholders": json.loads(row["stakeholders"]),
        "created_at": row["created_at"],
    }


def list_cards(search: str | None = None) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM knowledge_cards ORDER BY id DESC"
        ).fetchall()
    cards = [_row_to_dict(r) for r in rows]
    if search:
        s = search.lower()
        cards = [
            c for c in cards
            if s in c["source_name"].lower()
            or s in c["raw_text"].lower()
            or any(s in r.lower() for r in c["requirements"])
            or any(s in a["text"].lower() for a in c["action_items"])
            or any(s in k.lower() for k in c["kpis"])
            or any(s in st.lower() for st in c["stakeholders"])
        ]
    return cards


def delete_card(card_id: int) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM knowledge_cards WHERE id = ?", (card_id,))
