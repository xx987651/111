"""Count lines, whitespace-separated words, and characters in a UTF-8 file."""

import argparse
import sys


def count_file(path):
    lines = words = chars = 0
    # Preserve line endings so CRLF counts as two characters.
    with open(path, encoding="utf-8", newline="") as stream:
        for line in stream:
            lines += 1
            words += len(line.split())
            chars += len(line)
    return lines, words, chars


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="Path to the text file")
    args = parser.parse_args(argv)
    try:
        lines, words, chars = count_file(args.file)
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"lines: {lines}")
    print(f"words: {words}")
    print(f"chars: {chars}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
