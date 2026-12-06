"""shelf stats"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone

from shelf.models import STATUSES, Book
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("stats", help="show how many books you have in each status")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    this_year = datetime.now(timezone.utc).year
    for line in summarize(store.load(), this_year):
        print(line)
    return 0


def summarize(books: list[Book], year: int) -> list[str]:
    """The stats lines: a count per status, then the books finished in ``year`` (UTC)."""
    lines = [f"{status}: {sum(book.status == status for book in books)}" for status in STATUSES]
    finished = sum(
        book.status == "done" and book.finished_at is not None
        and utc_year(book.finished_at) == year
        for book in books
    )
    lines.append(f"finished this year: {finished}")
    return lines


def utc_year(timestamp: str) -> int:
    moment = datetime.fromisoformat(timestamp)
    if moment.tzinfo is None:  # stored timestamps are UTC
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc).year
