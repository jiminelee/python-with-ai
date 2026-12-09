"""A tiny vector store kept in memory (Chapter 15)."""

from ai import embed


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum([x * y for x, y in zip(a, b)])
    length_a = sum([x * x for x in a]) ** 0.5
    length_b = sum([y * y for y in b]) ** 0.5
    return dot / (length_a * length_b)


class VectorStore:
    def __init__(self):
        self.items = []

    def add(self, chunks: list[dict]) -> None:
        texts = [chunk["source"] + ": " + chunk["text"] for chunk in chunks]
        vectors = embed(texts, "document")
        for chunk, vector in zip(chunks, vectors):
            self.items.append({
                "source": chunk["source"],
                "text": chunk["text"],
                "vector": vector,
            })

    def search(self, question_vector: list[float], k: int = 3) -> list[tuple]:
        scored = []
        for item in self.items:
            score = cosine_similarity(question_vector, item["vector"])
            scored.append((score, item["source"], item["text"]))
        return sorted(scored, reverse=True)[:k]
