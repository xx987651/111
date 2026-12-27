import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("wordcount.py").resolve()


class WordcountCLITests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "sample.txt"

    def run_cli(self):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(self.path)],
            capture_output=True,
            text=True,
        )

    def assert_counts(self, content, lines, words, chars):
        self.path.write_bytes(content.encode("utf-8"))
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            result.stdout, f"lines: {lines}\nwords: {words}\nchars: {chars}\n"
        )

    def test_multiline_file(self):
        self.assert_counts("Hello world\nPython CLI\n", 2, 4, 23)

    def test_empty_file(self):
        self.assert_counts("", 0, 0, 0)

    def test_no_trailing_newline(self):
        self.assert_counts("one two\nthree", 2, 3, 13)

    def test_missing_file(self):
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("error:", result.stderr.lower())
        self.assertIn(self.path.name, result.stderr)

    def test_whitespace_and_blank_lines(self):
        self.assert_counts(" \t\n\n", 2, 0, 4)

    def test_unicode_and_crlf(self):
        self.assert_counts("你好\r\n世界\t!", 2, 3, 8)


if __name__ == "__main__":
    unittest.main()
