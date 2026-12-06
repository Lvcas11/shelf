"""shelf list [--status STATUS] [--tag TAG]"""

from __future__ import annotations

import argparse

from shelf.models import STATUSES
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("list", help="show the books on your shelf")
    parser.add_argument("--status", choices=STATUSES, help="only show books with this status")
    parser.add_argument("--tag", help="only show books with this tag (case is ignored)")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = store.load()
    filters = []
    if args.status is not None:
        books = [book for book in books if book.status == args.status]
        filters.append(f"status {args.status}")
    if args.tag is not None:
        tag = args.tag.strip().lower()
        books = [book for book in books if tag in book.tags]
        filters.append(f"tag {tag}")
    if filters and not books:
        print(f"No books with {' and '.join(filters)}.")
        return 0
    if not books:
        print("Your shelf is empty. Add a book with: shelf add TITLE AUTHOR")
        return 0
    for book in books:
        print(book)
    return 0
