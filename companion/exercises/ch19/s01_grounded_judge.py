"""Exercise 5: a judge with no reference answer.

It reads the excerpts the answer was written from and checks that every
claim in the answer is in them. The answers come from AI_MODEL in .env.
"""

import csv
import time

from pydantic import BaseModel, ValidationError

from qa import answer_stream, search
from settings import AI_MODEL, client

JUDGE_MODEL = "qwen3.5:4b"
GROUNDED_INSTRUCTIONS = (
    "You check answers from a library help desk. "
    "You get the document excerpts the answer was written from, "
    "the question, and the answer. "
    "The answer is grounded if every claim in it is supported by the "
    "excerpts. Saying you don't know is grounded when the excerpts "
    "don't answer the question. "
    "Give a one-sentence reason, then your verdict."
)


class Grounded(BaseModel):
    reason: str
    grounded: bool


def check_grounded(
    excerpts: str, question: str, answer: str
) -> Grounded | None:
    prompt = (
        f"Document excerpts:\n\n{excerpts}\n\n"
        f"Question: {question}\n"
        f"Answer to check: {answer}"
    )
    try:
        response = client.responses.parse(
            model=JUDGE_MODEL,
            instructions=GROUNDED_INSTRUCTIONS,
            input=prompt,
            text_format=Grounded,
            temperature=0,
            reasoning={"effort": "none"},
        )
        return Grounded.model_validate_json(response.output_text)
    except ValidationError:
        return None


def evaluate(path: str) -> None:
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    grounded = 0
    start = time.time()
    for row in rows:
        hits = search("eval", row["question"])
        answer = ""
        for piece in answer_stream(row["question"], hits):
            answer += piece
        excerpts = "\n\n".join(
            [f"[{source}]\n{text}" for _, source, text in hits]
        )
        verdict = check_grounded(excerpts, row["question"], answer)
        if verdict is None:
            print(f"???? {row['question']} (the judge broke the format)")
        elif verdict.grounded:
            grounded += 1
            print(f"ok   {row['question']}")
        else:
            print(f"MISS {row['question']}")
            print(f"     answer: {answer}")
            print(f"     reason: {verdict.reason}")
    seconds = time.time() - start
    print(f"\nAnswers: {AI_MODEL}, judge: {JUDGE_MODEL}")
    print(f"Grounded: {grounded}/{len(rows)}")
    print(f"Time: {seconds:.0f} seconds")


if __name__ == "__main__":
    evaluate("eval_questions.csv")
