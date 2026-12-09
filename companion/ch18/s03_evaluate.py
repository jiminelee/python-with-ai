"""Ask every question in eval_questions.csv and score the answers."""

import csv
import time

from qa import answer_stream, search, sources_of
from settings import AI_MODEL


def has_fact(answer: str, must_include: str) -> bool:
    answer = answer.lower()
    for phrase in must_include.split("|"):
        phrase = phrase.strip().lower()
        if phrase and phrase in answer:
            return True
    return False


def evaluate(path: str) -> None:
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    facts = 0
    sources = 0
    start = time.time()
    for row in rows:
        hits = search("eval", row["question"])
        answer = ""
        for piece in answer_stream(row["question"], hits):
            answer += piece
        fact_ok = has_fact(answer, row["must_include"])
        source_ok = (
            row["source"] == "none" or row["source"] in sources_of(hits)
        )
        if fact_ok:
            facts += 1
        if source_ok:
            sources += 1
        mark = "ok  " if fact_ok and source_ok else "MISS"
        print(f"{mark} {row['question']}")
        if not fact_ok:
            print(f"     answer: {answer}")
        if not source_ok:
            print(f"     sources: {sources_of(hits)}")
    seconds = time.time() - start
    print(f"\nModel: {AI_MODEL}")
    print(f"Facts: {facts}/{len(rows)}, sources: {sources}/{len(rows)}")
    print(f"Time: {seconds:.0f} seconds")


if __name__ == "__main__":
    evaluate("eval_questions.csv")
