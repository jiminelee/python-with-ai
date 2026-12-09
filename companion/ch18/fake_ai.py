"""A fake AI client for tests: fixed answers, no Ollama needed.

It has only the parts our code uses:
client.embeddings.create() and client.responses.create().
"""


class FakeItem:
    def __init__(self, embedding: list[float]):
        self.embedding = embedding


class FakeEmbeddingResponse:
    def __init__(self, data: list[FakeItem]):
        self.data = data


class FakeEvent:
    def __init__(self, delta: str):
        self.type = "response.output_text.delta"
        self.delta = delta


class FakeEmbeddings:
    def create(self, model: str, input: list[str]) -> FakeEmbeddingResponse:
        # Every text gets the same small vector. Tests don't check search.
        return FakeEmbeddingResponse([FakeItem([1.0, 0.0]) for _ in input])


class FakeResponses:
    def create(self, model: str, instructions: str, input: str,
               temperature: float = 0, reasoning: dict | None = None,
               stream: bool = True) -> list[FakeEvent]:
        return [FakeEvent("This is "), FakeEvent("a fake answer.")]


class FakeClient:
    def __init__(self):
        self.embeddings = FakeEmbeddings()
        self.responses = FakeResponses()
