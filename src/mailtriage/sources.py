"""Mail sources (IMAP or a folder of .eml files) and SMTP sending."""
from __future__ import annotations

import email
import imaplib
import os
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from email.policy import default
from email.utils import parseaddr
from pathlib import Path


@dataclass
class Mail:
    message_id: str
    sender: str
    sender_name: str
    subject: str
    body: str


def parse(raw: bytes) -> Mail:
    msg = email.message_from_bytes(raw, policy=default)
    part = msg.get_body(preferencelist=("plain", "html"))
    body = part.get_content() if part else ""
    name, addr = parseaddr(msg.get("From", ""))
    return Mail(msg.get("Message-ID", "").strip() or f"<{hash(raw)}@local>", addr.lower(),
                name or addr.split("@")[0], str(msg.get("Subject", "")), body.strip())


def from_folder(folder: Path) -> list[Mail]:
    return [parse(p.read_bytes()) for p in sorted(folder.glob("*.eml"))]


def from_imap(limit: int = 50) -> list[Mail]:  # pragma: no cover - needs a live server
    box = imaplib.IMAP4_SSL(os.environ["IMAP_HOST"])
    box.login(os.environ["IMAP_USER"], os.environ["IMAP_PASSWORD"])
    box.select("INBOX")
    _, ids = box.search(None, "UNSEEN")
    out = []
    for i in ids[0].split()[-limit:]:
        _, data = box.fetch(i, "(BODY.PEEK[])")
        out.append(parse(data[0][1]))
    box.logout()
    return out


def send(to: str, subject: str, body: str, in_reply_to: str | None = None) -> bool:
    """Send via SMTP when configured; otherwise a dry-run that returns False."""
    if not os.getenv("SMTP_HOST"):
        return False
    msg = EmailMessage()  # pragma: no cover - needs a live server
    msg["From"], msg["To"] = os.environ["SMTP_FROM"], to
    msg["Subject"] = subject if subject.lower().startswith("re:") else f"Re: {subject}"
    if in_reply_to:
        msg["In-Reply-To"] = msg["References"] = in_reply_to
    msg.set_content(body)
    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587"))) as s:
        s.starttls()
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        s.send_message(msg)
    return True
