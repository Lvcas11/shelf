import unicodedata

from tests.support import ShelfTestCase


class SearchCommandTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.shelf("add", "Dune", "Frank Herbert")
        self.shelf("add", "One Hundred Years of Solitude", "Gabriel García Márquez",
                   "--status", "reading")
        self.shelf("add", "Dune Messiah", "Frank Herbert", "--status", "done")
        self.shelf("add", "Kindred", "Octavia E. Butler")

    def search(self, *args):
        result = self.shelf("search", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return result.stdout.splitlines()

    def test_a_title_match_prints_the_books_in_list_format_and_order(self):
        self.assertEqual(self.search("Dune"), [
            "#1 [to-read] Dune by Frank Herbert",
            "#3 [done] Dune Messiah by Frank Herbert",
        ])

    def test_an_author_match(self):
        self.assertEqual(self.search("Butler"), ["#4 [to-read] Kindred by Octavia E. Butler"])

    def test_matching_matches_part_of_a_word(self):
        self.assertEqual(self.search("ndre"), [
            "#2 [reading] One Hundred Years of Solitude by Gabriel García Márquez",
            "#4 [to-read] Kindred by Octavia E. Butler",
        ])

    def test_matching_ignores_case(self):
        self.assertEqual(self.search("kINDRED"), ["#4 [to-read] Kindred by Octavia E. Butler"])

    def test_matching_ignores_case_of_accented_letters(self):
        expected = ["#2 [reading] One Hundred Years of Solitude by Gabriel García Márquez"]

        for text in ("GARCÍA", "garcía", "MÁRQUEZ"):
            with self.subTest(text=text):
                self.assertEqual(self.search(text), expected)

    def test_decomposed_accents_match_composed_ones(self):
        # Some terminals (macOS) send "í" as "i" plus a combining accent.
        decomposed = unicodedata.normalize("NFD", "GARCÍA")
        self.assertNotEqual(decomposed, "GARCÍA")

        self.assertEqual(self.search(decomposed), [
            "#2 [reading] One Hundred Years of Solitude by Gabriel García Márquez",
        ])

    def test_no_match_says_so_and_exits_0(self):
        self.assertEqual(self.search("Tolstoy"), ['No books match "Tolstoy".'])

    def test_search_on_an_empty_shelf_says_no_match(self):
        self.shelf_path.unlink()

        self.assertEqual(self.search("Dune"), ['No books match "Dune".'])
        self.assertFalse(self.shelf_path.exists())

    def test_text_is_required(self):
        result = self.shelf("search")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("usage: shelf search", result.stderr)

    def test_empty_or_whitespace_only_text_is_a_usage_error(self):
        before = self.shelf_path.read_bytes()

        for text in ("", "   ", "\t"):
            with self.subTest(text=text):
                result = self.shelf("search", text)

                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("usage: shelf search", result.stderr)
                self.assertTrue(
                    result.stderr.endswith("shelf search: error: text must not be empty\n"),
                    result.stderr,
                )
        self.assertEqual(self.shelf_path.read_bytes(), before)

    def test_search_does_not_modify_the_shelf_file(self):
        before = self.shelf_path.read_bytes()

        self.search("Dune")
        self.search("nothing here")

        self.assertEqual(self.shelf_path.read_bytes(), before)
