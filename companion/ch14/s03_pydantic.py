"""Check answers against a Pydantic model."""

from pydantic import ValidationError

from models import Review
from settings import AI_MODEL, client


def check_by_hand() -> None:
    good = Review.model_validate_json(
        '{"sentiment": "negative", "score": 2, "summary": "Room was taken."}'
    )
    print(good)
    print(good.score + 1)

    try:
        Review.model_validate_json(
            '{"sentiment": "angry", "score": 9, "summary": "Room was taken."}'
        )
    except ValidationError as error:
        print(error)


def first_try() -> None:
    response = client.responses.parse(
        model=AI_MODEL,
        instructions="Read the library review. Fill in every field.",
        input="The study room was booked even though I reserved it.",
        text_format=Review,
        temperature=0,
        reasoning={"effort": "none"},
    )
    review = response.output_parsed
    print(review)
    print(review.sentiment, review.score)

def analyze_review(text: str) -> Review | None:
    try:
        response = client.responses.parse(
            model=AI_MODEL,
            instructions="Read the library review. Fill in every field.",
            input=text,
            text_format=Review,
            temperature=0,
            reasoning={"effort": "none"},
        )
        return Review.model_validate_json(response.output_text)
    except ValidationError as error:
        print("The model broke the rules:", error.error_count(), "error(s)")
        return None



if __name__ == "__main__":
    check_by_hand()
    first_try()
    print(analyze_review("Best library in town. Five stars!"))
