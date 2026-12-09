"""Library Q&A, step 4: the API and the web page."""

from collections.abc import Iterator

from fastapi import FastAPI, UploadFile
from fastapi.responses import StreamingResponse

from models import Answer, Documents, Question, Sources
from qa import (
    add_document,
    answer_stream,
    list_documents,
    search,
    sources_of,
)

app = FastAPI(title="Library Q&A")


@app.post("/documents/{session_id}")
def upload(session_id: str, file: UploadFile) -> Documents:
    name = file.filename or "document"
    text = file.file.read().decode("utf-8")
    add_document(session_id, name, text)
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
