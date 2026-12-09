"""Exercise 1: what changes if we leave out the prefixes?"""

from chunking import load_chunks
from embeddings import cosine_similarity
from settings import AI_EMBED_MODEL, client


def embed_raw(texts: list[str]) -> list[list[float]]:
    response = client.embeddings.create(model=AI_EMBED_MODEL, input=texts)
    return [item.embedding for item in response.data]


def top_source(question: str, chunks: list[dict], with_prefix: bool) -> str:
    texts = [chunk["text"] for chunk in chunks]
    if with_prefix:
        question = "search_query: " + question
        texts = ["search_document: " + text for text in texts]
    vectors = embed_raw([question] + texts)
    scored = []
    for chunk, vector in zip(chunks, vectors[1:]):
        score = cosine_similarity(vectors[0], vector)
        scored.append((score, chunk["source"], chunk["text"]))
    score, source, text = sorted(scored, reverse=True)[0]
    return f"{score:.3f} [{source}] {text[:40]}"


chunks = load_chunks("data/guide")
questions = ["Can I reserve a book that is checked out?",
             "Do you have parking?"]
for question in questions:
    print(question)
    print("  with prefixes:   ", top_source(question, chunks, True))
    print("  without prefixes:", top_source(question, chunks, False))
