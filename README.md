# Muse + Codex Collaboration Test

This repository is a test space for Muse and Codex working together through GitHub.

## Workflow

1. Muse breaks down the task and creates an issue with clear acceptance criteria.
2. Codex implements the change on a branch and opens a pull request.
3. Muse reviews the pull request, runs checks, and requests changes if needed.
4. After approval, the change is merged.

## Wordcount CLI

Count lines, whitespace-separated words, and characters in a UTF-8 text file.

```sh
printf 'Hello world\nPython CLI\n' > sample.txt
python3 wordcount.py sample.txt
```

Output:

```text
lines: 2
words: 4
chars: 23
```

Characters include whitespace and the original line endings. A final line without
a newline is counted, and an empty file has zero lines.

## CSV statistics CLI

Analyze the rows and columns of a CSV file:

```sh
python3 csvstats.py examples/people.csv
```

Output:

```text
rows: 5
column: name
  type: text
  count: 5
  missing: 0
column: age
  type: numeric
  count: 4
  missing: 1
  min: 20.0
  max: 50.0
  mean: 35.0
  median: 35.0
column: city
  type: text
  count: 5
  missing: 0
```

For JSON output:

```sh
python3 csvstats.py examples/people.csv --format json
```

Output:

```json
{
  "rows": 5,
  "columns": [
    {
      "name": "name",
      "count": 5,
      "missing": 0,
      "type": "text",
      "unique": 5,
      "min": null,
      "max": null,
      "mean": null,
      "median": null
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
      "median": 35.0
    },
    {
      "name": "city",
      "count": 5,
      "missing": 0,
      "type": "text",
      "unique": 3,
      "min": null,
      "max": null,
      "mean": null,
      "median": null
    }
  ]
}
```

Repeat `--column` to select columns in the desired order, for example:

```sh
python3 csvstats.py examples/people.csv --column age --column city
```

Run the tests with `python3 -m unittest`.
