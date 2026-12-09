"""Exercise 1: the AI judge from Section 19.1, with a model of its own."""

from pydantic import BaseModel, ValidationError

from settings import client

JUDGE_INSTRUCTIONS = (
    "You grade answers from a library help desk. "
    "Compare the answer with the reference answer. "
    "The answer is correct if it says the same thing as the reference. "
    "Extra details are fine if they don't contradict it. "
    "Give a one-sentence reason, then your verdict."
)


class Verdict(BaseModel):
    reason: str
    correct: bool


def judge(
    question: str, reference: str, answer: str, model: str
) -> Verdict | None:
    prompt = (
        f"Question: {question}\n"
        f"Reference answer: {reference}\n"
        f"Answer to grade: {answer}"
    )
    try:
        response = client.responses.parse(
            model=model,
            instructions=JUDGE_INSTRUCTIONS,
            input=prompt,
            text_format=Verdict,
            temperature=0,
            reasoning={"effort": "none"},
        )
        return Verdict.model_validate_json(response.output_text)
    except ValidationError:
        return None
