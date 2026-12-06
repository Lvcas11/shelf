"""The shelf file format version, seen through the real command line."""

import json
import shutil

from tests.support import PROJECT_ROOT, ShelfTestCase

V1_FIXTURE = PROJECT_ROOT / "tests" / "fixtures" / "shelf-v1.json"
V2_FIXTURE = PROJECT_ROOT / "tests" / "fixtures" / "shelf-v2.json"


class VersionOneFileTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        shutil.copyfile(V1_FIXTURE, self.shelf_path)

    def test_list_reads_a_version_1_file_without_rewriting_it(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Dune by Frank Herbert", result.stdout)
        self.assertIn("Kindred by Octavia E. Butler", result.stdout)
        self.assertEqual(self.shelf_path.read_bytes(), V1_FIXTURE.read_bytes())

    def test_the_next_command_that_saves_writes_version_3(self):
        original = json.loads(V1_FIXTURE.read_text(encoding="utf-8"))

        self.assertEqual(self.shelf("list").returncode, 0)
        result = self.shelf("start", "1")

        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 3)
        expected = [dict(original[0], status="reading", tags=[]), dict(original[1], tags=[])]
        self.assertEqual(data["books"], expected)


class VersionTwoFileTest(ShelfTestCase):
    def setUp(self) -> None:
        super().setUp()
        shutil.copyfile(V2_FIXTURE, self.shelf_path)

    def test_list_reads_a_version_2_file_without_tags_or_rewriting_it(self):
        result = self.shelf("list")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "#1 [to-read] Dune by Frank Herbert",
            "#2 [done] Kindred by Octavia E. Butler",
        ])
        self.assertEqual(self.shelf_path.read_bytes(), V2_FIXTURE.read_bytes())

    def test_adding_a_tagged_book_writes_version_3(self):
        original = json.loads(V2_FIXTURE.read_text(encoding="utf-8"))["books"]

        result = self.shelf("add", "Hyperion", "Dan Simmons", "--tag", "sci-fi")

        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(self.shelf_path.read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 3)
        self.assertEqual(data["books"][:2], [dict(record, tags=[]) for record in original])
        self.assertEqual(data["books"][2]["tags"], ["sci-fi"])


class UnknownVersionTest(ShelfTestCase):
    CONTENT = b'{"version": 99, "books": []}\n'

    def test_every_command_fails_and_leaves_the_file_alone(self):
        self.shelf_path.write_bytes(self.CONTENT)

        for command in (
            ["list"],
            ["add", "Dune", "Frank Herbert"],
            ["start", "1"],
            ["finish", "1"],
        ):
            with self.subTest(command=command[0]):
                result = self.shelf(*command)

                self.assertEqual(result.returncode, 1)
                self.assertEqual(
                    result.stderr, "shelf: error: unsupported shelf file version 99\n"
                )
                self.assertEqual(self.shelf_path.read_bytes(), self.CONTENT)
