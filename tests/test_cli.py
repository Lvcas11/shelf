import json

from tests.support import ShelfTestCase


class AddCommandTest(ShelfTestCase):
    def test_add_prints_the_new_book(self):
        result = self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert\n")

    def test_add_writes_to_shelf_path_and_not_to_home(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertTrue(self.shelf_path.exists())
        self.assertFalse((self.home / ".shelf.json").exists())

    def assertUsageError(self, result, message):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("usage: shelf add", result.stderr)
        self.assertTrue(
            result.stderr.endswith(f"shelf add: error: {message}\n"), result.stderr
        )
        self.assertFalse(self.shelf_path.exists())

    def test_add_rejects_an_empty_title(self):
        result = self.shelf("add", "", "Frank Herbert")

        self.assertUsageError(result, "title must not be empty")

    def test_add_rejects_a_whitespace_only_title(self):
        result = self.shelf("add", "   ", "Frank Herbert")

        self.assertUsageError(result, "title must not be empty")

    def test_add_rejects_an_unknown_status(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--status", "finished")

        self.assertUsageError(
            result, "unknown status 'finished' (use to-read, reading or done)"
        )

    def stored_tags(self):
        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        return [book["tags"] for book in data["books"]]

    def test_add_stores_repeated_tags_in_the_order_given(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--tag", "classics")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Added #1 [to-read] Dune by Frank Herbert (sci-fi, classics)\n")
        self.assertEqual(self.stored_tags(), [["sci-fi", "classics"]])

    def test_add_without_tags_stores_an_empty_list(self):
        self.shelf("add", "Dune", "Frank Herbert")

        self.assertEqual(self.stored_tags(), [[]])

    def test_add_normalizes_tags_and_drops_duplicates(self):
        result = self.shelf(
            "add", "Dune", "Frank Herbert",
            "--tag", "Sci-Fi", "--tag", " sci-fi ", "--tag", " Classics", "--tag", "SCI-FI",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.stored_tags(), [["sci-fi", "classics"]])

    def test_add_accepts_commas_and_parentheses_inside_a_tag(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--tag", "a,b (c)")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.stored_tags(), [["a,b (c)"]])

    def test_add_rejects_a_whitespace_only_tag(self):
        result = self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--tag", " ")

        self.assertUsageError(result, "tag must not be empty")


class ListCommandTest(ShelfTestCase):
    def test_an_empty_shelf_explains_how_to_add_a_book(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Your shelf is empty", result.stdout)

    def test_list_shows_every_book_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [reading] Kindred by Octavia E. Butler",
        ])

    def test_status_filter_shows_only_matching_books_in_id_order(self):
        self.shelf("add", "Dune", "Frank Herbert", "--status", "reading")
        self.shelf("add", "Kindred", "Octavia E. Butler")
        self.shelf("add", "Beloved", "Toni Morrison", "--status", "reading")

        result = self.shelf("list", "--status", "reading")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "#1 [reading] Dune by Frank Herbert",
            "#3 [reading] Beloved by Toni Morrison",
        ])

    def test_status_filter_accepts_every_valid_status(self):
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")
        self.shelf("add", "Beloved", "Toni Morrison", "--status", "done")

        for status, expected in [
            ("to-read", "#1 [to-read] Dune by Frank Herbert\n"),
            ("reading", "#2 [reading] Kindred by Octavia E. Butler\n"),
            ("done", "#3 [done] Beloved by Toni Morrison\n"),
        ]:
            with self.subTest(status=status):
                result = self.shelf("list", "--status", status)

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, expected)

    def test_status_filter_with_no_match_says_so(self):
        self.shelf("add", "Dune", "Frank Herbert")

        result = self.shelf("list", "--status", "done")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status done.\n")

    def test_status_filter_on_an_empty_shelf_says_no_match(self):
        result = self.shelf("list", "--status", "reading")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with status reading.\n")

    def test_an_invalid_status_is_a_usage_error_naming_the_valid_values(self):
        result = self.shelf("list", "--status", "bogus")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        for status in ("to-read", "reading", "done"):
            self.assertIn(status, result.stderr)

    def test_list_shows_tags_after_the_author_and_untagged_books_as_before(self):
        self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--tag", "classics")
        self.shelf("add", "Kindred", "Octavia E. Butler")

        result = self.shelf("list")

        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert (sci-fi, classics)",
            "#2 [to-read] Kindred by Octavia E. Butler",
        ])

    def test_tag_filter_shows_only_books_with_that_tag_ignoring_case(self):
        self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--tag", "classics")
        self.shelf("add", "Hyperion", "Dan Simmons", "--tag", "classics", "--tag", "Sci-Fi")

        result = self.shelf("list", "--tag", "SCI-FI")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert (sci-fi)",
            "#3 [to-read] Hyperion by Dan Simmons (classics, sci-fi)",
        ])

    def test_tag_filter_combines_with_status_filter(self):
        self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi", "--status", "reading")
        self.shelf("add", "Hyperion", "Dan Simmons", "--tag", "sci-fi")
        self.shelf("add", "Kindred", "Octavia E. Butler", "--status", "reading")

        result = self.shelf("list", "--tag", "sci-fi", "--status", "reading")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "#1 [reading] Dune by Frank Herbert (sci-fi)\n")

    def test_tag_filter_with_no_match_says_so(self):
        self.shelf("add", "Dune", "Frank Herbert", "--tag", "sci-fi")

        result = self.shelf("list", "--tag", "work")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "No books with tag work.\n")


class StartAndFinishCommandTest(ShelfTestCase):
    def test_start_then_finish_a_book(self):
        self.shelf("add", "Dune", "Frank Herbert")

        started = self.shelf("start", "1")
        finished = self.shelf("finish", "1")

        self.assertEqual(started.stdout, "Started #1 [reading] Dune by Frank Herbert\n")
        self.assertEqual(finished.stdout, "Finished #1 [done] Dune by Frank Herbert\n")

    def test_an_unknown_id_is_an_error(self):
        result = self.shelf("finish", "42")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, "shelf: error: no book with id 42\n")


class UsageTest(ShelfTestCase):
    def test_a_missing_command_is_a_usage_error(self):
        result = self.shelf()

        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: shelf", result.stderr)
