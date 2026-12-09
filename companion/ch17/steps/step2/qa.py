"""Library Q&A: the guide for everyone, plus each visitor's own files."""

from chunking import chunk_text, load_chunks
from vector_store import VectorStore

guide = VectorStore()
guide.add(load_chunks("data/guide"))
print(f"Library guide ready: {len(guide.items)} chunks")

uploads: dict[str, VectorStore] = {}
documents: dict[str, list[str]] = {}


def list_documents(session_id: str) -> list[str]:
    return ["Willow Creek Library guide"] + documents.get(session_id, [])


def count_uploads(session_id: str) -> int:
    return len(documents.get(session_id, []))


def add_document(session_id: str, name: str, text: str) -> int:
    chunks = chunk_text(name, text)
    if not chunks:
        return 0
    if session_id not in uploads:
        uploads[session_id] = VectorStore()
        documents[session_id] = []
    uploads[session_id].add(chunks)
    documents[session_id].append(name)
    return len(chunks)

