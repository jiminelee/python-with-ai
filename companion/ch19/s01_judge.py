"""Score every answer in eval_questions.csv with the AI judge."""

import csv
import time

from judge import judge
from qa import answer_stream, search
from settings import AI_MODEL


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
        verdict = judge(row["question"], row["reference"], answer)
        if verdict is None:
            print(f"???? {row['question']} (the judge broke the format)")
        elif verdict.correct:
            right += 1
            print(f"ok   {row['question']}")
        else:
            print(f"MISS {row['question']}")
            print(f"     reason: {verdict.reason}")
    seconds = time.time() - start
    print(f"\nModel: {AI_MODEL}")
    print(f"Judged right: {right}/{len(rows)}")
    print(f"Time: {seconds:.0f} seconds")


if __name__ == "__main__":
    evaluate("eval_questions.csv")
