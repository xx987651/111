"""Analyze the values in each column of a CSV file."""

import argparse
import csv
import json
import math
import statistics
import sys


def analyze_csv(path):
    """Return row counts and inferred statistics for the CSV at *path*.

    Header names and field values are stripped of surrounding whitespace.
    Rows with fewer fields than the header are padded with missing values.
    """
    with open(path, encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.reader(csv_file)
        try:
            header = next(reader)
        except StopIteration:
            raise ValueError("CSV file has no header") from None

        names = [name.strip() for name in header]
        if not names or any(not name for name in names):
            raise ValueError("CSV header contains a blank name")
        if len(set(names)) != len(names):
            raise ValueError("CSV header contains duplicate names")

        values = [[] for _ in names]
        missing = [0] * len(names)
        rows = 0

        for row in reader:
            if len(row) > len(names):
                raise ValueError("CSV row has more fields than the header")
            rows += 1
            for index in range(len(names)):
                value = row[index].strip() if index < len(row) else ""
                if value:
                    values[index].append(value)
                else:
                    missing[index] += 1

    columns = []
    for name, column_values, missing_count in zip(names, values, missing):
        numeric_values = []
        for value in column_values:
            try:
                number = float(value)
            except ValueError:
                break
            if not math.isfinite(number):
                break
            numeric_values.append(number)

        is_numeric = bool(column_values) and len(numeric_values) == len(
            column_values
        )
        column = {
            "name": name,
            "count": len(column_values),
            "missing": missing_count,
            "type": "numeric" if is_numeric else "text",
            "unique": len(set(column_values)),
            "min": None,
            "max": None,
            "mean": None,
            "median": None,
        }
        if is_numeric:
            ordered = sorted(numeric_values)
            middle = len(ordered) // 2
            if len(ordered) % 2:
                median = ordered[middle]
            else:
                # Halving first avoids overflow when both values are large.
                median = ordered[middle - 1] / 2 + ordered[middle] / 2
            column.update(
                min=min(numeric_values),
                max=max(numeric_values),
                mean=float(statistics.mean(numeric_values)),
                median=float(median),
            )
        columns.append(column)

    return {"rows": rows, "columns": columns}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="CSV file to analyze")
    parser.add_argument(
        "--format", choices=("text", "json"), default="text", help="output format"
    )
    parser.add_argument(
        "--column", action="append", help="select a column; may be repeated"
    )
    args = parser.parse_args(argv)

    try:
        result = analyze_csv(args.path)
        if args.column is not None:
            columns_by_name = {column["name"]: column for column in result["columns"]}
            for name in args.column:
                if name not in columns_by_name:
                    raise ValueError(f"unknown column: {name}")
            result["columns"] = [columns_by_name[name] for name in args.column]
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"rows: {result['rows']}")
        for column in result["columns"]:
            print(f"column: {column['name']}")
            for field in ("type", "count", "missing"):
                print(f"  {field}: {column[field]}")
            if column["type"] == "numeric":
                for field in ("min", "max", "mean", "median"):
                    print(f"  {field}: {column[field]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
