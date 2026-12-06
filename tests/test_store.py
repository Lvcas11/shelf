import json
import os
import shutil
from dataclasses import fields
from datetime import datetime
from unittest import mock

from shelf.models import SCHEMA_VERSION, Book
from shelf.store import BookNotFound, ShelfError, Store, UnsupportedVersion, default_path
from tests.support import PROJECT_ROOT, ShelfTestCase

# A shelf file written by the program before versioning: a bare JSON list.
V1_FIXTURE = PROJECT_ROOT / "tests" / "fixtures" / "shelf-v1.json"
# A shelf file written by version 2, before tags: a versioned object.
V2_FIXTURE = PROJECT_ROOT / "tests" / "fixtures" / "shelf-v2.json"

# The stored fields of one book, for each schema version of the shelf file.
PINNED_FIELDS = {
    1: {"id", "title", "author", "status", "added_at", "finished_at"},
    2: {"id", "title", "author", "status", "added_at", "finished_at"},
    3: {"id", "title", "author", "status", "added_at", "finished_at", "tags"},
}


class StoreTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.store = Store(self.shelf_path)

    def test_a_missing_file_is_an_empty_shelf(self):
        self.assertEqual(self.store.load(), [])

    def test_add_assigns_increasing_ids_and_persists(self):
        self.store.add("Dune", "Frank Herbert")
        self.store.add("Kindred", "Octavia E. Butler", "reading")

        books = Store(self.shelf_path).load()

        self.assertEqual([(b.id, b.title, b.status) for b in books], [
            (1, "Dune", "to-read"),
            (2, "Kindred", "reading"),
        ])

    def test_the_file_is_a_versioned_object_of_books(self):
        self.store.add("Dune", "Frank Herbert")

        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))

        self.assertEqual(set(data), {"version", "books"})
        self.assertEqual(data["version"], SCHEMA_VERSION)
        self.assertEqual(set(data["books"][0]), PINNED_FIELDS[SCHEMA_VERSION])
        self.assertEqual(data["books"][0]["tags"], [])

    def test_book_fields_match_the_pinned_fields_of_the_schema_version(self):
        # Adding or removing a Book field means a new file format: bump
        # SCHEMA_VERSION and pin the new version's fields below.
        self.assertIn(SCHEMA_VERSION, PINNED_FIELDS, "pin the fields of the new version")
        self.assertEqual({f.name for f in fields(Book)}, PINNED_FIELDS[SCHEMA_VERSION])

    def test_a_version_1_book_has_the_version_1_fields(self):
        records = json.loads(V1_FIXTURE.read_text(encoding="utf-8"))

        self.assertIsInstance(records, list)
        for record in records:
            self.assertEqual(set(record), PINNED_FIELDS[1])

    def test_a_version_1_file_loads_and_saves_as_version_3_with_the_same_books(self):
        shutil.copyfile(V1_FIXTURE, self.shelf_path)
        original = json.loads(V1_FIXTURE.read_text(encoding="utf-8"))

        books = self.store.load()
        self.assertEqual([book.tags for book in books], [[] for _ in original])
        self.assertEqual([book.to_dict() for book in books], [dict(r, tags=[]) for r in original])
        self.store.save(books)

        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data, {"version": 3, "books": [dict(r, tags=[]) for r in original]})

    def test_loading_does_not_rewrite_a_version_1_file(self):
        shutil.copyfile(V1_FIXTURE, self.shelf_path)

        self.store.load()

        self.assertEqual(self.shelf_path.read_bytes(), V1_FIXTURE.read_bytes())

    def test_a_version_2_book_has_the_version_2_fields(self):
        data = json.loads(V2_FIXTURE.read_text(encoding="utf-8"))

        self.assertEqual(data["version"], 2)
        for record in data["books"]:
            self.assertEqual(set(record), PINNED_FIELDS[2])

    def test_a_version_2_file_loads_with_no_tags_and_saves_as_version_3(self):
        shutil.copyfile(V2_FIXTURE, self.shelf_path)
        original = json.loads(V2_FIXTURE.read_text(encoding="utf-8"))["books"]

        books = self.store.load()
        self.assertEqual([book.tags for book in books], [[] for _ in original])
        self.store.save(books)

        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data, {"version": 3, "books": [dict(r, tags=[]) for r in original]})

    def test_loading_does_not_rewrite_a_version_2_file(self):
        shutil.copyfile(V2_FIXTURE, self.shelf_path)

        self.store.load()

        self.assertEqual(self.shelf_path.read_bytes(), V2_FIXTURE.read_bytes())

    def test_add_stores_the_tags_it_is_given(self):
        self.store.add("Dune", "Frank Herbert", tags=["sci-fi", "classics"])

        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))

        self.assertEqual(data["books"][0]["tags"], ["sci-fi", "classics"])
        self.assertEqual(Store(self.shelf_path).load()[0].tags, ["sci-fi", "classics"])

    def test_an_unknown_version_fails_and_leaves_the_file_alone(self):
        content = b'{"version": 99, "books": []}\n'
        self.shelf_path.write_bytes(content)

        with self.assertRaises(UnsupportedVersion) as raised:
            self.store.load()
        self.assertIsInstance(raised.exception, ShelfError)
        self.assertEqual(str(raised.exception), "unsupported shelf file version 99")
        with self.assertRaises(UnsupportedVersion):
            self.store.add("Dune", "Frank Herbert")

        self.assertEqual(self.shelf_path.read_bytes(), content)

    def test_finishing_a_book_records_when(self):
        book = self.store.add("Dune", "Frank Herbert")
        self.assertIsNone(book.finished_at)

        finished = self.store.move(book.id, "done")

        self.assertEqual(finished.status, "done")
        datetime.fromisoformat(finished.finished_at)  # raises if not a timestamp

    def test_moving_an_unknown_book_fails(self):
        with self.assertRaises(BookNotFound):
            self.store.move(42, "reading")

    def test_path_comes_from_shelf_path_or_defaults_to_home(self):
        with mock.patch.dict(os.environ, {"SHELF_PATH": str(self.shelf_path)}):
            self.assertEqual(default_path(), self.shelf_path)
        with mock.patch.dict(os.environ, {"HOME": str(self.home), "USERPROFILE": str(self.home)}):
            os.environ.pop("SHELF_PATH", None)
            self.assertEqual(default_path(), self.home / ".shelf.json")
