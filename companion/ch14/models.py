"""The shapes of the answers we want from the AI."""

from typing import Literal

from pydantic import BaseModel, Field


class Review(BaseModel):
    sentiment: Literal["positive", "negative", "neutral"]
    score: int = Field(ge=1, le=5, description="1 is terrible, 5 is great")
    summary: str


class Event(BaseModel):
    name: str
    day: str
    time: str
    ages: str | None = None


class EventList(BaseModel):
    events: list[Event]
