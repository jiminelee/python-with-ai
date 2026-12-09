"""Library Q&A: the guide for everyone, plus each visitor's own files."""

from collections.abc import Iterator

from ai import embed, stream_answer
from chunking import chunk_text, load_chunks
from vector_store import VectorStore

INSTRUCTIONS = (
    "You answer questions using only the document excerpts you are given. "
    "If the excerpts don't contain the answer, say you don't know. "
    "Use plain text, at most three sentences."
)

guide = VectorStore()
guide.add(load_chunks("data/guide"))
print(f"Library guide ready: {len(guide.items)} chunks")

uploads: dict[str, VectorStore] = {}
documents: dict[str, list[str]] = {}


def list_documents(session_id: str) -> list[str]:
    return ["Willow Creek Library guide"] + documents.get(session_id, [])


def count_uploads(session_id: str) -> int:
    return len(documents.get(session_id, []))


def clear_documents(session_id: str) -> None:
    uploads[session_id] = VectorStore()
    documents[session_id] = []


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


def search(session_id: str, question: str, k: int = 3) -> list[tuple]:
    question_vector = embed([question], "query")[0]
    hits = guide.search(question_vector, k)
    if session_id in uploads:
        hits = hits + uploads[session_id].search(question_vector, k)
    return sorted(hits, reverse=True)[:k]


def sources_of(hits: list[tuple]) -> list[str]:
    sources = []
    for score, source, text in hits:
        if source not in sources:
            sources.append(source)
    return sources


def answer_stream(question: str, hits: list[tuple]) -> Iterator[str]:
    excerpts = "\n\n".join([f"[{source}]\n{text}" for _, source, text in hits])
    prompt = f"Document excerpts:\n\n{excerpts}\n\nQuestion: {question}"
    for piece in stream_answer(INSTRUCTIONS, prompt):
        yield piece
