"""Exercise 2: /chat plus an endpoint that shows what the bot remembers."""

from fastapi import FastAPI, HTTPException

from chatbot import Chatbot
from models import ChatReply, ChatRequest, History
from settings import AI_MODEL, client

PERSONALITY = (
    "You are the friendly help desk at Willow Creek Library. "
    "Answer in at most two sentences, in plain text."
)

app = FastAPI(title="Willow Creek Library API")
bots: dict[str, Chatbot] = {}


@app.post("/chat")
def chat(request: ChatRequest) -> ChatReply:
    if request.session_id not in bots:
        bots[request.session_id] = Chatbot(client, AI_MODEL, PERSONALITY)
    bot = bots[request.session_id]
    reply = bot.ask(request.message)
    return ChatReply(
        session_id=request.session_id,
        reply=reply,
        remembered=len(bot.messages),
    )


@app.get("/history/{session_id}")
def history(session_id: str) -> History:
    if session_id not in bots:
        raise HTTPException(status_code=404, detail="No such session")
    return History(session_id=session_id, messages=bots[session_id].messages)
