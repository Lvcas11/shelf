"""shelf add TITLE AUTHOR [--status STATUS] [--tag TAG ...]"""

from __future__ import annotations

import argparse

from shelf.models import STATUSES, normalize_tags
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("add", help="add a book to your shelf")
    parser.add_argument("title")
    parser.add_argument("author")
    parser.add_argument("--status", default="to-read", help="to-read (default), reading or done")
    parser.add_argument(
        "--tag", action="append", default=[], dest="tags", metavar="TAG",
        help="a tag for the book; repeat it for several tags",
    )
    parser.set_defaults(handler=run, parser=parser)


def run(args: argparse.Namespace, store: Store) -> int:
    # parser.error prints the usage and exits with 2, like any other usage error.
    if not args.title.strip():
        args.parser.error("title must not be empty")
    if args.status not in STATUSES:
        choices = ", ".join(STATUSES[:-1]) + f" or {STATUSES[-1]}"
        args.parser.error(f"unknown status {args.status!r} (use {choices})")
    if any(not tag.strip() for tag in args.tags):
        args.parser.error("tag must not be empty")
    book = store.add(args.title, args.author, args.status, normalize_tags(args.tags))
    print(f"Added {book}")
    return 0
