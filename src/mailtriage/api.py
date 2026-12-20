"""Review-queue API: pull mail, list pending drafts by priority, approve/edit/reject."""
from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .queue import ReviewQueue
from .sources import from_folder, from_imap

app = FastAPI(title="Email Triage Agent", version="1.0.0")
q = ReviewQueue(os.getenv("TRIAGE_DB", "triage.db"))


class Decision(BaseModel):
    approve: bool
    edited_reply: str | None = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/sync")
def sync() -> dict:
    mails = from_imap() if os.getenv("IMAP_HOST") else from_folder(
        Path(os.getenv("MAIL_DIR", "examples/inbox")))
    return {"ingested": q.ingest(mails)}


@app.get("/queue")
def queue() -> list[dict]:
    return q.pending()


@app.post("/queue/{item_id}")
def decide(item_id: int, d: Decision) -> dict:
    try:
        return q.decide(item_id, d.approve, d.edited_reply)
    except KeyError:
        raise HTTPException(404, "not found") from None
    except ValueError as e:
        raise HTTPException(409, str(e)) from None


@app.get("/stats")
def stats() -> dict:
    return q.stats()
