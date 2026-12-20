"""SQLite-backed review queue: nothing is sent without human approval."""
from __future__ import annotations

import json
import sqlite3
import time

from .sources import Mail, send
from .triage import Triage, triage


class ReviewQueue:
    def __init__(self, path: str = "triage.db"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS items(
            id INTEGER PRIMARY KEY, message_id TEXT UNIQUE, sender TEXT, subject TEXT,
            category TEXT, priority INT, sentiment TEXT, summary TEXT, entities TEXT,
            draft TEXT, status TEXT, sent INT DEFAULT 0, created REAL, decided REAL)""")

    def ingest(self, mails: list[Mail]) -> int:
        n = 0
        for m in mails:
            if self.db.execute("SELECT 1 FROM items WHERE message_id=?",
                               (m.message_id,)).fetchone():
                continue
            t: Triage = triage(m)
            status = "auto_archived" if t.category == "spam" else "pending"
            self.db.execute(
                "INSERT INTO items(message_id,sender,subject,category,priority,sentiment,summary,"
                "entities,draft,status,created) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (m.message_id, m.sender, m.subject, t.category, t.priority, t.sentiment,
                 t.summary, json.dumps(t.entities), t.reply, status, time.time()))
            n += 1
        self.db.commit()
        return n

    def pending(self) -> list[dict]:
        rows = self.db.execute("SELECT * FROM items WHERE status='pending' "
                               "ORDER BY priority, created").fetchall()
        return [{**dict(r), "entities": json.loads(r["entities"])} for r in rows]

    def decide(self, item_id: int, approve: bool, edited_reply: str | None = None) -> dict:
        row = self.db.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()
        if not row:
            raise KeyError(item_id)
        if row["status"] != "pending":
            raise ValueError(f"item already {row['status']}")
        body = edited_reply if edited_reply is not None else row["draft"]
        sent = send(row["sender"], row["subject"], body, row["message_id"]) if approve else False
        status = "approved" if approve else "rejected"
        self.db.execute("UPDATE items SET status=?, draft=?, sent=?, decided=? WHERE id=?",
                        (status, body, int(sent), time.time(), item_id))
        self.db.commit()
        return {"id": item_id, "status": status, "sent": sent}

    def stats(self) -> dict:
        rows = self.db.execute("SELECT category, status, COUNT(*) n FROM items "
                               "GROUP BY category, status").fetchall()
        return {"by_category_status": [dict(r) for r in rows]}



