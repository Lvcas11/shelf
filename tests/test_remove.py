from shelf.store import BookNotFound, Store
from tests.support import ShelfTestCase


class RemoveCommandTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Beloved", "Toni Morrison")

    def listed(self):
        return self.shelf("list").stdout.splitlines()

    def test_remove_with_yes_removes_the_book_and_prints_it(self):
        result = self.shelf("remove", "2", "--yes")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Removed #2 [reading] Kindred by Octavia E. Butler\n")
        self.assertEqual(result.stderr, "")
        self.assertNotIn("#2 [reading] Kindred by Octavia E. Butler", self.listed())

    def test_the_remaining_books_keep_their_ids(self):
        self.shelf("remove", "2", "--yes")

        self.assertEqual(self.listed(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#3 [to-read] Beloved by Toni Morrison",
        ])

    def test_remove_without_yes_keeps_the_book_and_explains_how_to_confirm(self):
        before = self.shelf_path.read_bytes()

        result = self.shelf("remove", "1")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            result.stderr,
            "Would remove #1 [to-read] Dune by Frank Herbert. "
            "Run again with --yes to confirm.\n",
        )
        self.assertEqual(self.shelf_path.read_bytes(), before)
        self.assertIn("#1 [to-read] Dune by Frank Herbert", self.listed())

    def test_an_unknown_id_is_an_error_with_or_without_yes(self):
        before = self.shelf_path.read_bytes()

        for args in (["remove", "42"], ["remove", "42", "--yes"]):
            with self.subTest(args=args):
                result = self.shelf(*args)

                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, "")
                self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")
                self.assertEqual(self.shelf_path.read_bytes(), before)

    def test_a_non_numeric_id_is_a_usage_error(self):
        result = self.shelf("remove", "dune", "--yes")

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf remove", result.stderr)


class StoreRemoveTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.store = Store(self.shelf_path)
        self.store.add("Dune", "Frank Herbert")
        self.store.add("Kindred", "Octavia E. Butler")

    def test_remove_returns_the_book_and_persists_the_rest(self):
        removed = self.store.remove(1)

        self.assertEqual((removed.id, removed.title), (1, "Dune"))
        self.assertEqual(
            [(b.id, b.title) for b in Store(self.shelf_path).load()], [(2, "Kindred")]
        )

    def test_removing_an_unknown_book_fails_and_saves_nothing(self):
        before = self.shelf_path.read_bytes()

        with self.assertRaises(BookNotFound):
            self.store.remove(42)

        self.assertEqual(self.shelf_path.read_bytes(), before)

    def test_remove_goes_through_load_and_save(self):
        calls = []
        load, save = self.store.load, self.store.save
        self.store.load = lambda: calls.append("load") or load()
        self.store.save = lambda books: calls.append("save") or save(books)

        self.store.remove(2)

        self.assertEqual(calls, ["load", "save"])
