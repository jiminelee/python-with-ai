"""One server for everything: /chat, /chat/stream, /reset, and the page."""

from collections.abc import Iterator

from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from openai import APIConnectionError, APITimeoutError

from chatbot import Chatbot
from models import ChatReply, ChatRequest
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


@app.post("/chat")
def chat(request: ChatRequest) -> ChatReply:
    bot = get_bot(request.session_id)
    try:
        reply = bot.ask(request.message)
    except APITimeoutError:
        raise HTTPException(status_code=504, detail="The AI took too long.")
    except APIConnectionError:
        raise HTTPException(status_code=503, detail="The AI isn't answering.")
    return ChatReply(
        session_id=request.session_id,
        reply=reply,
        remembered=len(bot.messages),
    )


@app.post("/chat/stream", response_class=StreamingResponse)
def chat_stream(request: ChatRequest) -> Iterator[str]:
    bot = get_bot(request.session_id)
    for piece in bot.stream(request.message):
        yield piece


@app.post("/reset/{session_id}")
def reset(session_id: str) -> dict:
    if session_id in bots:
        bots[session_id].reset()
    return {"session_id": session_id, "remembered": 0}


# Send index.html, style.css, and chat.js from the web folder.
# The API paths above are checked first.
app.frontend("/", directory="web")
