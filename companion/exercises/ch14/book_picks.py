"""Exercise 1: three book picks as a list of objects."""

from pydantic import BaseModel, Field

from settings import AI_MODEL, client


class BookPick(BaseModel):
    title: str
    author: str
    reason: str = Field(description="One short sentence")


class Picks(BaseModel):
    picks: list[BookPick] = Field(min_length=3, max_length=3)


response = client.responses.parse(
    model=AI_MODEL,
    input="Recommend three classic novels for a teenager.",
    text_format=Picks,
    reasoning={"effort": "none"},
)
for number, pick in enumerate(response.output_parsed.picks, start=1):
    print(f"{number}. {pick.title} by {pick.author}: {pick.reason}")
