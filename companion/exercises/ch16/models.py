"""Exercise 3: messages longer than 500 characters are turned away."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=500)


class ChatReply(BaseModel):
    session_id: str
    reply: str
    remembered: int


class History(BaseModel):
    session_id: str
    messages: list[dict]
