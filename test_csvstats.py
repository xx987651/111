import os
import tempfile
import unittest

from csvstats import analyze_csv


class AnalyzeCsvTests(unittest.TestCase):
    def analyze(self, contents):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "data.csv")
            with open(path, "w", encoding="utf-8", newline="") as csv_file:
                csv_file.write(contents)
            return analyze_csv(path)

    def test_mixed_columns_missing_and_even_median(self):
        result = self.analyze(
            "number,category\n"
            " 1 , apple \n"
            "3,banana\n"
            " ,apple\n"
            "7,  \n"
            "9,banana\n"
        )
        self.assertEqual(result["rows"], 5)
        self.assertEqual(
            result["columns"],
            [
                {
                    "name": "number",
                    "count": 4,
                    "missing": 1,
                    "type": "numeric",
                    "unique": 4,
                    "min": 1.0,
                    "max": 9.0,
                    "mean": 5.0,
                    "median": 5.0,
                },
                {
                    "name": "category",
                    "count": 4,
                    "missing": 1,
                    "type": "text",
                    "unique": 2,
                    "min": None,
                    "max": None,
                    "mean": None,
                    "median": None,
                },
            ],
        )

    def test_header_only(self):
        result = self.analyze("first,second\n")
        self.assertEqual(result["rows"], 0)
        for column in result["columns"]:
            self.assertEqual(column["count"], 0)
            self.assertEqual(column["missing"], 0)
            self.assertEqual(column["type"], "text")
            self.assertEqual(column["unique"], 0)
            for key in ("min", "max", "mean", "median"):
                self.assertIsNone(column[key])

    def test_quoted_commas_and_newlines(self):
        result = self.analyze('label,value\n"hello, world",1\n"two\nlines",2\n')
        self.assertEqual(result["rows"], 2)
        self.assertEqual(result["columns"][0]["unique"], 2)
        self.assertEqual(result["columns"][1]["mean"], 1.5)

    def test_bom(self):
        result = self.analyze("\ufeffname,value\nexample,1\n")
        self.assertEqual([column["name"] for column in result["columns"]], ["name", "value"])

    def test_short_row(self):
        result = self.analyze("a,b,c\n1,2\n")
        self.assertEqual(result["rows"], 1)
        self.assertEqual(result["columns"][2]["missing"], 1)
        self.assertEqual(result["columns"][2]["count"], 0)

    def test_long_row_raises(self):
        with self.assertRaises(ValueError):
            self.analyze("a,b\n1,2,3\n")

    def test_duplicate_headers_raise(self):
        with self.assertRaises(ValueError):
            self.analyze("a,a\n")
        with self.assertRaises(ValueError):
            self.analyze("a, a \n")

    def test_blank_header_raises(self):
        with self.assertRaises(ValueError):
            self.analyze("a,  \n")

    def test_empty_file_raises(self):
        with self.assertRaises(ValueError):
            self.analyze("")

    def test_nonfinite_values_make_column_text(self):
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value):
                result = self.analyze("value\n1\n" + value + "\n")
                column = result["columns"][0]
                self.assertEqual(column["type"], "text")
                for key in ("min", "max", "mean", "median"):
                    self.assertIsNone(column[key])

    def test_missing_file_raises_oserror(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(OSError):
                analyze_csv(os.path.join(directory, "missing.csv"))

    def test_large_finite_values(self):
        column = self.analyze("value\n1e308\n1e308\n")["columns"][0]
        self.assertEqual(column["mean"], 1e308)
        self.assertEqual(column["median"], 1e308)


if __name__ == "__main__":
    unittest.main()
