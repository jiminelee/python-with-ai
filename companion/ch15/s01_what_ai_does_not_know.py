"""Ask about Willow Creek Library without giving the AI any documents."""

from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    input="At Willow Creek Library, how long can I borrow a book? "
    "Answer in one sentence.",
    temperature=0,
    reasoning={"effort": "none"},
)
print(response.output_text)
