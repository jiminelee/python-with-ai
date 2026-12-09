"""Score the answers again, this time also looking for wrong claims."""

import csv
import time

from qa import answer_stream, search, sources_of
from settings import AI_MODEL


def contains_any(text: str, phrases: str) -> bool:
    if not phrases:
        return False
    text = text.lower()
    for phrase in phrases.split("|"):
        phrase = phrase.strip().lower()
        if phrase and phrase in text:
            return True
    return False


def is_right(answer: str, row: dict) -> bool:
    if contains_any(answer, row["must_not_include"]):
        return False
    return contains_any(answer, row["must_include"])


def evaluate(path: str) -> None:
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    right = 0
    start = time.time()
    for row in rows:
        hits = search("eval", row["question"])
        answer = ""
        for piece in answer_stream(row["question"], hits):
            answer += piece
        source_ok = (
            row["source"] == "none" or row["source"] in sources_of(hits)
        )
        if is_right(answer, row) and source_ok:
            right += 1
        else:
            print(f"MISS {row['question']}")
            print(f"     answer: {answer}")
            print(f"     sources: {sources_of(hits)}")
    seconds = time.time() - start
    print(f"\nModel: {AI_MODEL}")
    print(f"Right: {right}/{len(rows)}")
    print(f"Time: {seconds:.0f} seconds")


if __name__ == "__main__":
    evaluate("eval_questions.csv")
