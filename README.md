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

Run the tests with `python3 -m unittest`.
