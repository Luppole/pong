import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from records import Records


class RecordsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "records.json"

    def test_nothing_to_show_before_the_first_match(self):
        self.assertEqual(Records(self.path).lines(), ())

    def test_matches_are_remembered(self):
        records = Records(self.path)
        self.assertTrue(records.add("hard", True, 12))
        self.assertFalse(records.add("hard", False, 5))
        records.add("easy", True, 3)
        again = Records(self.path)
        self.assertEqual(again.lines(), ("Won-lost: easy 1-0    hard 1-1", "Longest rally: 12"))

    def test_a_broken_file_is_ignored(self):
        for text in ("", "[]", '{"rally": 3}', '{"rally": 1, "levels": {"easy": [1]}}'):
            self.path.write_text(text, "utf-8")
            self.assertEqual(Records(self.path).levels, {})

    def test_a_folder_that_cannot_be_written_to_is_fine(self):
        Records(self.path / "missing" / "x.json").add("easy", True, 1)


if __name__ == "__main__":
    unittest.main()
