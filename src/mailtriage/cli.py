"""CLI: triage a folder of .eml files and print the review queue."""
import argparse
from pathlib import Path

from .queue import ReviewQueue
from .sources import from_folder

LABEL = {1: "URGENT", 2: "high", 3: "normal", 4: "low"}


def main() -> None:
    ap = argparse.ArgumentParser(prog="email-triage-agent")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--db", default=":memory:")
    a = ap.parse_args()
    q = ReviewQueue(a.db)
    print(f"ingested {q.ingest(from_folder(a.folder))}")
    for it in q.pending():
        print(f"[{LABEL[it['priority']]:>6}] {it['category']:<11} {it['sender']:<26} "
              f"{it['subject'][:40]}  {it['entities']['order_ids'] or ''}")


if __name__ == "__main__":
    main()
