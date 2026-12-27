"""Tests for the csvstats command-line interface."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "csvstats.py"
PEOPLE = ROOT / "examples" / "people.csv"


class CsvStatsCLITests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *(str(arg) for arg in args)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_json_structure_and_values(self):
        result = self.run_cli(PEOPLE, "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            json.loads(result.stdout),
            {
                "rows": 5,
                "columns": [
                    {
                        "name": "name",
                        "count": 5,
                        "missing": 0,
                        "type": "text",
                        "unique": 5,
                        "min": None,
                        "max": None,
                        "mean": None,
                        "median": None,
                    },
                    {
                        "name": "age",
                        "count": 4,
                        "missing": 1,
                        "type": "numeric",
                        "unique": 4,
                        "min": 20.0,
                        "max": 50.0,
                        "mean": 35.0,
                        "median": 35.0,
                    },
                    {
                        "name": "city",
                        "count": 5,
                        "missing": 0,
                        "type": "text",
                        "unique": 3,
                        "min": None,
                        "max": None,
                        "mean": None,
                        "median": None,
                    },
                ],
            },
        )

    def test_text_output(self):
        result = self.run_cli(PEOPLE)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(
            result.stdout,
            "rows: 5\n"
            "column: name\n"
            "  type: text\n"
            "  count: 5\n"
            "  missing: 0\n"
            "column: age\n"
            "  type: numeric\n"
            "  count: 4\n"
            "  missing: 1\n"
            "  min: 20.0\n"
            "  max: 50.0\n"
            "  mean: 35.0\n"
            "  median: 35.0\n"
            "column: city\n"
            "  type: text\n"
            "  count: 5\n"
            "  missing: 0\n",
        )

    def test_column_filtering_and_order(self):
        for output_format in ("json", "text"):
            with self.subTest(output_format=output_format):
                result = self.run_cli(
                    PEOPLE, "--format", output_format,
                    "--column", "city", "--column", "age",
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                if output_format == "json":
                    data = json.loads(result.stdout)
                    self.assertEqual(data["rows"], 5)
                    self.assertEqual(
                        [column["name"] for column in data["columns"]],
                        ["city", "age"],
                    )
                else:
                    self.assertTrue(result.stdout.startswith("rows: 5\ncolumn: city\n"))
                    self.assertIn("column: age\n", result.stdout)
                    self.assertNotIn("column: name\n", result.stdout)
                    self.assertLess(
                        result.stdout.index("column: city\n"),
                        result.stdout.index("column: age\n"),
                    )

    def test_unknown_column(self):
        result = self.run_cli(PEOPLE, "--column", "age", "--column", "unknown")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("error: unknown column: unknown", result.stderr)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli(Path(directory) / "missing.csv")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.startswith("error: "))
        self.assertNotIn("Traceback", result.stderr)

    def test_invalid_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"
            path.write_text("name,name\nAlice,Bob\n", encoding="utf-8")
            result = self.run_cli(path)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "error: CSV header contains duplicate names\n")


if __name__ == "__main__":
    unittest.main()
