"""Look inside a whole Response object."""

from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    instructions="Answer in one short sentence.",
    input="What is a library card?",
    reasoning={"effort": "none"},
)

print(response.model_dump_json(indent=2, exclude_none=True))
