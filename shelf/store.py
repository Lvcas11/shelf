"""Reading and writing the shelf file.

The shelf is one JSON file: ``~/.shelf.json``, or the file named by the
``SHELF_PATH`` environment variable. The file is a JSON object,
``{"version": SCHEMA_VERSION, "books": [...]}``, with one object per book (see
``Book.to_dict``). Older files still load: version 1, a bare JSON list of
books, and version 2, the same object without ``tags``. Their books get no
tags, and the next save writes them in the current version.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from shelf.models import SCHEMA_VERSION, Book

# Versioned object files this program reads. Versions 1 and 2 have no tags;
# Book's default fills in an empty list.
READABLE_VERSIONS = (2, SCHEMA_VERSION)

PATH_VARIABLE = "SHELF_PATH"


class ShelfError(Exception):
    """A problem the command line reports to the user without a traceback."""


class BookNotFound(ShelfError):
    def __init__(self, book_id: int) -> None:
        super().__init__(f"no book with id {book_id}")


class UnsupportedVersion(ShelfError):
    def __init__(self, version: object) -> None:
        super().__init__(f"unsupported shelf file version {version}")


def default_path() -> Path:
    """``$SHELF_PATH`` if it is set, otherwise ``~/.shelf.json``."""
    configured = os.environ.get(PATH_VARIABLE)
    return Path(configured).expanduser() if configured else Path.home() / ".shelf.json"


class Store:
    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else default_path()

    def load(self) -> list[Book]:
        if not self.path.exists():
            return []
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return [Book.from_dict(record) for record in book_records(data)]

    def save(self, books: list[Book]) -> None:
        data = {"version": SCHEMA_VERSION, "books": [book.to_dict() for book in books]}
        # Write a temporary file and swap it in, so an interrupted save
        # never leaves a half-written shelf behind.
        temporary = self.path.with_name(self.path.name + ".tmp")
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.path)

    def add(
        self, title: str, author: str, status: str = "to-read", tags: list[str] | None = None
    ) -> Book:
        books = self.load()
        next_id = max((book.id for book in books), default=0) + 1
        book = Book(id=next_id, title=title, author=author, tags=list(tags or []))
        book.move_to(status)
        books.append(book)
        self.save(books)
        return book

    def move(self, book_id: int, status: str) -> Book:
        books = self.load()
        book = find(books, book_id)
        book.move_to(status)
        self.save(books)
        return book


def book_records(data: object) -> list:
    """The book records of a parsed shelf file, in any version this program reads."""
    if isinstance(data, list):  # version 1: a bare list of books
        return data
    version = data.get("version") if isinstance(data, dict) else None
    if version not in READABLE_VERSIONS:
        raise UnsupportedVersion(version)
    return data["books"]


def find(books: list[Book], book_id: int) -> Book:
    for book in books:
        if book.id == book_id:
            return book
    raise BookNotFound(book_id)
