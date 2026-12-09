"""Exercise 2: a generator that yields the words of a file one by one."""

from collections.abc import Iterator


def words_in(path: str) -> Iterator[str]:
    with open(path, encoding="utf-8") as file:
        for line in file:
            for word in line.split():
                yield word


count = 0
for word in words_in("notice.txt"):
    count += 1
    if count <= 5:
        print(word)
print(count, "words in total")
