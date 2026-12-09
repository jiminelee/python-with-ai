"""What a request to /chat must look like, and what comes back."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=2000)


class ChatReply(BaseModel):
    session_id: str
    reply: str
    remembered: int
