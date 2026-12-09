"""A tiny vector store: a list of chunks with their embeddings."""

import json

from chunking import load_chunks
from embeddings import cosine_similarity, embed


class VectorStore:
    def __init__(self):
        self.items = []

    def add(self, chunks: list[dict]) -> None:
        if not chunks:
            return
        # Add the section title, so "The main entrance has a ramp"
        # is easier to find as part of "Accessibility".
        texts = [chunk["source"] + ": " + chunk["text"] for chunk in chunks]
        vectors = embed(texts, "document")
        for chunk, vector in zip(chunks, vectors):
            self.items.append({
                "source": chunk["source"],
                "text": chunk["text"],
                "vector": vector,
            })

    def search(self, question: str, k: int = 3) -> list[dict]:
        question_vector = embed([question], "query")[0]
        scored = []
        for item in self.items:
            score = cosine_similarity(question_vector, item["vector"])
            scored.append((score, item["source"], item["text"]))
        best = sorted(scored, reverse=True)[:k]
        return [
            {"score": score, "source": source, "text": text}
            for score, source, text in best
        ]

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(self.items, file)

    def load(self, path: str) -> None:
        with open(path, encoding="utf-8") as file:
            self.items = json.load(file)


if __name__ == "__main__":
    store = VectorStore()
    store.add(load_chunks("data/guide"))
    store.save("guide_vectors.json")
    print(len(store.items), "chunks stored")

    for hit in store.search("Is there a password for the internet?"):
        print(f"{hit['score']:.3f} [{hit['source']}] {hit['text'][:60]}")
