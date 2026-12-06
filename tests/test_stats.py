import json
import unittest
from datetime import datetime, timezone

from shelf.commands.stats import summarize
from shelf.models import Book
from tests.support import ShelfTestCase


def book(book_id, status="to-read", finished_at=None):
    return Book(id=book_id, title=f"Book {book_id}", author="Someone", status=status,
                added_at="2020-01-01T00:00:00+00:00", finished_at=finished_at)


class SummarizeTest(unittest.TestCase):
    """The counts, with the year passed in: independent of today's date."""

    def test_counts_every_status_and_the_books_finished_this_year(self):
        books = [
            book(1), book(2),
            book(3, "reading"),
            book(4, "done", "2026-03-01T12:00:00+00:00"),
            book(5, "done", "2026-11-30T08:00:00+00:00"),
            book(6, "done", "2025-06-01T12:00:00+00:00"),
        ]

        self.assertEqual(summarize(books, 2026), [
            "to-read: 2",
            "reading: 1",
            "done: 3",
            "finished this year: 2",
        ])

    def test_an_empty_shelf_prints_zeros(self):
        self.assertEqual(summarize([], 2026), [
            "to-read: 0",
            "reading: 0",
            "done: 0",
            "finished this year: 0",
        ])

    def test_the_year_boundary_is_in_utc(self):
        books = [
            book(1, "done", "2025-12-31T23:59:59+00:00"),  # last year
            book(2, "done", "2026-01-01T00:00:00+00:00"),  # this year
            book(3, "done", "2026-12-31T23:59:59+00:00"),  # this year
            book(4, "done", "2027-01-01T00:00:00+00:00"),  # next year
        ]

        self.assertEqual(summarize(books, 2026)[-1], "finished this year: 2")
        self.assertEqual(summarize(books, 2025)[-1], "finished this year: 1")

    def test_timestamps_with_another_offset_are_converted_to_utc(self):
        books = [
            # 2026-01-01 00:30 in Madrid is 2025-12-31 23:30 UTC.
            book(1, "done", "2026-01-01T00:30:00+01:00"),
            # 2025-12-31 20:00 in Montevideo is 2025-12-31 23:00 UTC.
            book(2, "done", "2025-12-31T20:00:00-03:00"),
            # 2025-12-31 22:00 in Montevideo is 2026-01-01 in UTC.
            book(3, "done", "2025-12-31T22:00:00-03:00"),
        ]

        self.assertEqual(summarize(books, 2026)[-1], "finished this year: 1")

    def test_only_done_books_count_as_finished(self):
        # A finished_at on a book that is not done does not count.
        books = [book(1, "reading", "2026-05-01T00:00:00+00:00"), book(2, "done", None)]

        self.assertEqual(summarize(books, 2026), [
            "to-read: 0",
            "reading: 1",
            "done: 1",
            "finished this year: 0",
        ])


class StatsCommandTest(ShelfTestCase):
    """The real command, on a shelf file written with chosen timestamps."""

    def write_shelf(self, books):
        data = {"version": 2, "books": [b.to_dict() for b in books]}
        self.shelf_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def test_stats_prints_the_four_lines(self):
        year = datetime.now(timezone.utc).year
        self.write_shelf([
            book(1), book(2),
            book(3, "reading"),
            book(4, "done", f"{year}-06-15T12:00:00+00:00"),
            book(5, "done", f"{year}-07-01T12:00:00+00:00"),
            book(6, "done", f"{year - 1}-06-15T12:00:00+00:00"),
        ])
        before = self.shelf_path.read_bytes()

        result = self.shelf("stats")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout,
                         "to-read: 2\nreading: 1\ndone: 3\nfinished this year: 2\n")
        self.assertEqual(self.shelf_path.read_bytes(), before)

    def test_a_book_finished_last_year_is_not_counted(self):
        year = datetime.now(timezone.utc).year
        self.write_shelf([book(1, "done", f"{year - 1}-12-31T12:00:00+00:00")])

        result = self.shelf("stats")

        self.assertEqual(result.stdout.splitlines()[-1], "finished this year: 0")

    def test_stats_on_an_empty_shelf_prints_zeros(self):
        result = self.shelf("stats")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout,
                         "to-read: 0\nreading: 0\ndone: 0\nfinished this year: 0\n")
        self.assertFalse(self.shelf_path.exists())

    def test_stats_reads_version_1_files_without_rewriting_them(self):
        self.shelf("add", "Dune", "Frank Herbert")
        records = json.loads(self.shelf_path.read_text(encoding="utf-8"))["books"]
        self.shelf_path.write_text(json.dumps(records), encoding="utf-8")
        before = self.shelf_path.read_bytes()

        result = self.shelf("stats")

        self.assertEqual(result.stdout.splitlines()[0], "to-read: 1")
        self.assertEqual(self.shelf_path.read_bytes(), before)
