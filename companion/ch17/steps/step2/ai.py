"""Every call to the AI goes through this file."""

from settings import AI_EMBED_MODEL, client

# nomic-embed-text's model card asks for these prefixes (Chapter 15).
PREFIXES = {"query": "search_query: ", "document": "search_document: "}


def embed(texts: list[str], kind: str) -> list[list[float]]:
    texts = [PREFIXES[kind] + text for text in texts]
    response = client.embeddings.create(model=AI_EMBED_MODEL, input=texts)
    return [item.embedding for item in response.data]
