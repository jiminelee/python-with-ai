"""Exercise 2: count the words in a text file given on the command line."""

import sys


def count_words(path: str) -> int:
    with open(path, encoding="utf-8") as file:
        return len(file.read().split())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python count_words.py FILE")
    else:
        print(count_words(sys.argv[1]), "words")
