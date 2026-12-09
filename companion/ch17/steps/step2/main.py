"""Library Q&A, step 2: upload documents."""

from fastapi import FastAPI, UploadFile

from models import Documents
from qa import add_document, list_documents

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

