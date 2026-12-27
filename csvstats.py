"""Analyze the values in each column of a CSV file."""

import csv
import math
import statistics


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
