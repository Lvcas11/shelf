"""shelf search TEXT"""

from __future__ import annotations

import argparse
import unicodedata

from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("search", help="find books by title or author")
    parser.add_argument("text", help="text to look for in titles and authors, ignoring case")
    parser.set_defaults(handler=run, parser=parser)


def run(args: argparse.Namespace, store: Store) -> int:
    # parser.error prints the usage and exits with 2, like any other usage error.
    if not args.text.strip():
        args.parser.error("text must not be empty")
    wanted = normalize(args.text)
    books = [
        book
        for book in store.load()
        if wanted in normalize(book.title) or wanted in normalize(book.author)
    ]
    if not books:
        print(f'No books match "{args.text}".')
        return 0
    for book in books:
        print(book)
    return 0


def normalize(text: str) -> str:
    """Compare text ignoring case and how accented letters are encoded."""
    return unicodedata.normalize("NFC", text).casefold()
