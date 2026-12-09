"""Answer questions from the library guide, and show the sources."""

from pathlib import Path

from chunking import load_chunks
from settings import AI_MODEL, client
from vector_store import VectorStore

INSTRUCTIONS = (
    "You are the help desk at Willow Creek Library. "
    "Answer using only the guide excerpts you are given. "
    "If the excerpts don't contain the answer, say you don't know "
    "and suggest asking the front desk. Use plain text, at most two sentences."
)


def build_store(vectors_path: str = "guide_vectors.json") -> VectorStore:
    store = VectorStore()
    if Path(vectors_path).exists():
        store.load(vectors_path)
    else:
        store.add(load_chunks("data/guide"))
        store.save(vectors_path)
    return store


def answer(store: VectorStore, question: str) -> dict:
    hits = store.search(question, k=3)
    excerpts = "\n\n".join(
        [f"[{hit['source']}]\n{hit['text']}" for hit in hits]
    )
    prompt = f"Guide excerpts:\n\n{excerpts}\n\nQuestion: {question}"
    response = client.responses.create(
        model=AI_MODEL,
        instructions=INSTRUCTIONS,
        input=prompt,
        temperature=0,
        reasoning={"effort": "none"},
    )
    sources = []
    for hit in hits:
        if hit["source"] not in sources:
            sources.append(hit["source"])
    return {"answer": response.output_text, "sources": sources}


if __name__ == "__main__":
    store = build_store()
    questions = [
        "How long can I borrow a book?",
        "Can I renew a book more than once?",
        "What's the Wi-Fi password?",
        "When does the Book Club meet?",
        "Can I bring my dog to the library?",
    ]
    for question in questions:
        result = answer(store, question)
        print("Q:", question)
        print("A:", result["answer"])
        print("Sources:", ", ".join(result["sources"]))
        print()
