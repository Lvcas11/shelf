import csv
import io
import json
import os
import subprocess
import sys

from tests.support import PROJECT_ROOT, ShelfTestCase

CSV_HEADER = ["id", "title", "author", "status", "added_at", "finished_at"]
MARKDOWN_HEADER = [
    "| ID | Title | Author | Status |",
    "| --- | --- | --- | --- |",
]


class ExportCommandTest(ShelfTestCase):
    def write_shelf(self, *books):
        """Write a shelf file with chosen ids and timestamps."""
        records = []
        for book in books:
            record = {
                "status": "to-read",
                "added_at": "2026-01-01T10:00:00+00:00",
                "finished_at": None,
            }
            record.update(book)
            records.append(record)
        self.shelf_path.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")

    def export_rows(self, fmt="csv"):
        result = self.shelf("export", "--format", fmt)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return list(csv.reader(io.StringIO(result.stdout)))

    # CSV

    def test_csv_writes_a_header_and_one_row_per_book_in_id_order(self):
        self.write_shelf(
            {"id": 2, "title": "Kindred", "author": "Octavia E. Butler",
             "status": "done", "added_at": "2026-01-02T10:00:00+00:00",
             "finished_at": "2026-02-01T09:30:00+00:00"},
            {"id": 1, "title": "Dune", "author": "Frank Herbert"},
        )

        self.assertEqual(self.export_rows(), [
            CSV_HEADER,
            ["1", "Dune", "Frank Herbert", "to-read", "2026-01-01T10:00:00+00:00", ""],
            ["2", "Kindred", "Octavia E. Butler", "done",
             "2026-01-02T10:00:00+00:00", "2026-02-01T09:30:00+00:00"],
        ])

    def test_csv_values_with_commas_quotes_and_line_breaks_survive(self):
        title = 'Gödel, Escher, Bach: "an Eternal" Golden Braid'
        author = "Douglas\nR. Hofstadter, \"Doug\"\r\nand co"
        self.write_shelf({"id": 1, "title": title, "author": author})

        # ShelfTestCase.shelf() decodes with universal newlines, which would
        # turn the \r\n inside the quoted field into \n. Read the raw bytes.
        env = dict(os.environ, SHELF_PATH=str(self.shelf_path), HOME=str(self.home))
        result = subprocess.run(
            [sys.executable, "-m", "shelf", "export", "--format", "csv"],
            cwd=PROJECT_ROOT, env=env, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        stdout = io.TextIOWrapper(io.BytesIO(result.stdout), encoding="utf-8", newline="")
        rows = list(csv.reader(stdout))

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], title)
        self.assertEqual(rows[1][2], author)

    def test_csv_on_an_empty_shelf_prints_only_the_header(self):
        self.assertEqual(self.export_rows(), [CSV_HEADER])

    def test_csv_on_a_shelf_file_that_does_not_exist_prints_only_the_header(self):
        self.assertEqual(self.export_rows(), [CSV_HEADER])
        self.assertFalse(self.shelf_path.exists())

    # Markdown

    def test_markdown_writes_a_table_in_id_order(self):
        self.write_shelf(
            {"id": 2, "title": "Kindred", "author": "Octavia E. Butler", "status": "reading"},
            {"id": 1, "title": "Dune", "author": "Frank Herbert"},
        )

        result = self.shelf("export", "--format", "markdown")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), MARKDOWN_HEADER + [
            "| 1 | Dune | Frank Herbert | to-read |",
            "| 2 | Kindred | Octavia E. Butler | reading |",
        ])

    def test_markdown_escapes_pipes_in_titles_and_authors(self):
        self.write_shelf({"id": 1, "title": "Either|Or", "author": "Søren | Kierkegaard"})

        result = self.shelf("export", "--format", "markdown")

        self.assertEqual(result.stdout.splitlines()[2],
                         r"| 1 | Either\|Or | Søren \| Kierkegaard | to-read |")

    def test_markdown_on_an_empty_shelf_prints_only_the_header_and_separator(self):
        self.write_shelf()

        result = self.shelf("export", "--format", "markdown")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), MARKDOWN_HEADER)

    # Arguments

    def test_format_is_required(self):
        result = self.shelf("export")

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("--format", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_an_unknown_format_is_a_usage_error(self):
        result = self.shelf("export", "--format", "json")

        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("invalid choice: 'json'", result.stderr)
        self.assertEqual(result.stdout, "")

    # Side effects

    def test_export_does_not_modify_the_shelf_file(self):
        self.write_shelf({"id": 1, "title": "Dune", "author": "Frank Herbert"})
        before = self.shelf_path.read_bytes()

        for fmt in ("csv", "markdown"):
            result = self.shelf("export", "--format", fmt)
            self.assertEqual(result.returncode, 0, result.stderr)

        self.assertEqual(self.shelf_path.read_bytes(), before)
        self.assertFalse((self.home / "shelf.json.tmp").exists())
        self.assertFalse((self.home / ".shelf.json").exists())
