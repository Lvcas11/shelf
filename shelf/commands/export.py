"""shelf export --format {csv,markdown}"""

from __future__ import annotations

import argparse
import csv
import sys

from shelf.models import Book
from shelf.store import Store

CSV_FIELDS = ("id", "title", "author", "status", "added_at", "finished_at")
MARKDOWN_COLUMNS = ("ID", "Title", "Author", "Status")


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "export",
        help="print your shelf as CSV or Markdown",
        description="Print your shelf as CSV or a Markdown table. "
        "Redirect it to save a file: shelf export --format csv > shelf.csv",
    )
    parser.add_argument(
        "--format", required=True, choices=("csv", "markdown"), help="the output format"
    )
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    books = sorted(store.load(), key=lambda book: book.id)
    if args.format == "csv":
        write_csv(books)
    else:
        write_markdown(books)
    return 0


def write_csv(books: list[Book]) -> None:
    writer = csv.writer(sys.stdout)
    writer.writerow(CSV_FIELDS)
    for book in books:
        record = book.to_dict()
        writer.writerow(["" if record[name] is None else record[name] for name in CSV_FIELDS])


def write_markdown(books: list[Book]) -> None:
    print(markdown_row(MARKDOWN_COLUMNS))
    print(markdown_row(["---"] * len(MARKDOWN_COLUMNS)))
    for book in books:
        print(markdown_row([str(book.id), book.title, book.author, book.status]))


def markdown_row(cells) -> str:
    return "| " + " | ".join(cell.replace("|", r"\|") for cell in cells) + " |"
