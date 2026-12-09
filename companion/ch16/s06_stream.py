"""Send the answer piece by piece with a StreamingResponse."""

from collections.abc import Iterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from chatbot import Chatbot
from models import ChatRequest
from settings import AI_MODEL, client

PERSONALITY = (
    "You are the friendly help desk at Willow Creek Library. "
    "Answer in at most two sentences, in plain text."
)

app = FastAPI(title="Willow Creek Library API")
bots: dict[str, Chatbot] = {}


def get_bot(session_id: str) -> Chatbot:
    if session_id not in bots:
        bots[session_id] = Chatbot(client, AI_MODEL, PERSONALITY)
    return bots[session_id]


@app.post("/chat/stream", response_class=StreamingResponse)
def chat_stream(request: ChatRequest) -> Iterator[str]:
    bot = get_bot(request.session_id)
    for piece in bot.stream(request.message):
        yield piece
