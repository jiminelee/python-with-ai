"""Exercise 3: try again when the model breaks the rules."""

from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from settings import AI_MODEL, client


class Rating(BaseModel):
    stars: int = Field(ge=1, le=5)
    mood: Literal["happy", "unhappy", "mixed"]


def rate(text: str, attempts: int = 3) -> Rating | None:
    for attempt in range(1, attempts + 1):
        try:
            response = client.responses.parse(
                model=AI_MODEL,
                instructions="Rate the library visit from 1 to 5 stars.",
                input=text,
                text_format=Rating,
                reasoning={"effort": "none"},
            )
            return Rating.model_validate_json(response.output_text)
        except ValidationError:
            print(f"Attempt {attempt} broke the rules. Trying again.")
    return None


print(rate("Great books, but the chairs are terrible."))
