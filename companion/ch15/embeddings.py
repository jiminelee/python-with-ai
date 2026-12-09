"""Turn text into vectors with the embedding model."""

from settings import AI_EMBED_MODEL, client

# nomic-embed-text's model card asks for these prefixes.
PREFIXES = {"query": "search_query: ", "document": "search_document: "}


def embed(texts: list[str], kind: str) -> list[list[float]]:
    prefix = PREFIXES[kind]
    response = client.embeddings.create(
        model=AI_EMBED_MODEL,
        input=[prefix + text for text in texts],
    )
    return [item.embedding for item in response.data]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum([x * y for x, y in zip(a, b)])
    length_a = sum([x * x for x in a]) ** 0.5
    length_b = sum([y * y for y in b]) ** 0.5
    if length_a == 0 or length_b == 0:
        return 0.0
    return dot / (length_a * length_b)


if __name__ == "__main__":
    vectors = embed(["How long can I borrow a book?"], "query")
    vector = vectors[0]
    print(len(vector), "numbers")
    print([round(number, 3) for number in vector[:5]], "...")
