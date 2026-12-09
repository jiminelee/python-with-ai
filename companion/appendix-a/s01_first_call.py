"""The first call from Chapter 1, now sent to OpenAI."""

from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    input="Say hello to a new library member in one sentence.",
)
print(response.output_text)
