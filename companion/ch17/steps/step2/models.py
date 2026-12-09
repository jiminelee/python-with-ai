"""What the API accepts and returns."""

from pydantic import BaseModel, Field


class Question(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=1, max_length=1000)


class Sources(BaseModel):
    sources: list[str]


class Answer(BaseModel):
    answer: str
    sources: list[str]


class Documents(BaseModel):
    documents: list[str]
