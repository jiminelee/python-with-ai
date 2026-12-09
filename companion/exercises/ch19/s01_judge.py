"""Exercise 1: score the answers with a judge that has its own model.

The answers come from AI_MODEL in .env. The judge always uses JUDGE_MODEL.
"""

import csv
import time

from judge import judge
from qa import answer_stream, search
from settings import AI_MODEL

JUDGE_MODEL = "qwen3.5:4b"  # the judge stays the same when AI_MODEL changes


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
        verdict = judge(
            row["question"], row["reference"], answer, JUDGE_MODEL
        )
        if verdict is None:
            print(f"???? {row['question']} (the judge broke the format)")
        elif verdict.correct:
            right += 1
            print(f"ok   {row['question']}")
        else:
            print(f"MISS {row['question']}")
            print(f"     answer: {answer}")
            print(f"     reason: {verdict.reason}")
    seconds = time.time() - start
    print(f"\nAnswers: {AI_MODEL}, judge: {JUDGE_MODEL}")
    print(f"Judged right: {right}/{len(rows)}")
    print(f"Time: {seconds:.0f} seconds")


if __name__ == "__main__":
    evaluate("eval_questions.csv")
