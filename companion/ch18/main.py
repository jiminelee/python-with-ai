"""Library Q&A: ask questions about the library guide and your own files."""

from collections.abc import Iterator

from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse
from openai import APIConnectionError, APITimeoutError, RateLimitError

from models import Answer, Documents, Question, Sources
from qa import (
    add_document,
    answer_stream,
    count_uploads,
    list_documents,
    search,
    sources_of,
)

MAX_FILE_BYTES = 20_000  # about 3,000 words
MAX_DOCUMENTS = 5  # per visitor, not counting the library guide
MAX_SESSION_ID = 100

app = FastAPI(title="Library Q&A")


def error_reply(status_code: int, detail: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": detail})


@app.exception_handler(APITimeoutError)
def ai_too_slow(request: Request, error: APITimeoutError) -> JSONResponse:
    return error_reply(504, "The AI took too long.")


@app.exception_handler(APIConnectionError)
def ai_not_answering(
    request: Request, error: APIConnectionError
) -> JSONResponse:
    return error_reply(503, "The AI isn't answering.")


@app.exception_handler(RateLimitError)
def ai_over_limit(request: Request, error: RateLimitError) -> JSONResponse:
    return error_reply(429, "The AI is over its limit. Try again later.")


@app.post("/documents/{session_id}")
def upload(session_id: str, file: UploadFile) -> Documents:
    if len(session_id) > MAX_SESSION_ID:
        raise HTTPException(status_code=400, detail="Session ID too long.")
    name = file.filename or ""
    if not name.lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Upload a .txt file.")
    if count_uploads(session_id) >= MAX_DOCUMENTS:
        raise HTTPException(status_code=400, detail="Too many documents.")
    data = file.file.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="The file is too big.")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Save the file as UTF-8.")
    if add_document(session_id, name[:-4], text) == 0:
        raise HTTPException(status_code=400, detail="The file is empty.")
    return Documents(documents=list_documents(session_id))


@app.get("/documents/{session_id}")
def documents(session_id: str) -> Documents:
    return Documents(documents=list_documents(session_id))


@app.post("/sources")
def sources(request: Question) -> Sources:
    hits = search(request.session_id, request.question)
    return Sources(sources=sources_of(hits))


@app.post("/ask")
def ask(request: Question) -> Answer:
    hits = search(request.session_id, request.question)
    answer = ""
    for piece in answer_stream(request.question, hits):
        answer += piece
    return Answer(answer=answer, sources=sources_of(hits))


@app.post("/ask/stream", response_class=StreamingResponse)
def ask_stream(request: Question) -> Iterator[str]:
    hits = search(request.session_id, request.question)
    for piece in answer_stream(request.question, hits):
        yield piece


# The page: index.html, style.css, and app.js (Section 17.4).
app.frontend("/", directory="web")
