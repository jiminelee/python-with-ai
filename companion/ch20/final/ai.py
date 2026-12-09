"""Every call to the AI goes through this file."""

from collections.abc import Iterator

from settings import AI_EMBED_MODEL, AI_MODEL, USE_OLLAMA, client

# nomic-embed-text's model card asks for these prefixes (Chapter 15).
PREFIXES = {"query": "search_query: ", "document": "search_document: "}


def embed(texts: list[str], kind: str) -> list[list[float]]:
    if USE_OLLAMA:
        texts = [PREFIXES[kind] + text for text in texts]
    response = client.embeddings.create(model=AI_EMBED_MODEL, input=texts)
    return [item.embedding for item in response.data]


def stream_answer(instructions: str, prompt: str) -> Iterator[str]:
    if USE_OLLAMA:
        stream = client.responses.create(
            model=AI_MODEL,
            instructions=instructions,
            input=prompt,
            temperature=0,
            reasoning={"effort": "none"},
            stream=True,
        )
    else:
        # Newer cloud models pick these settings themselves (Section 20.2).
        stream = client.responses.create(
            model=AI_MODEL,
            instructions=instructions,
            input=prompt,
            stream=True,
        )
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta
