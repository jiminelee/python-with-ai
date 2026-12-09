"""Ask for JSON that follows a schema, then read it as a dictionary."""

import json

from settings import AI_MODEL, client

schema = {
    "type": "object",
    "properties": {
        "sentiment": {
            "type": "string",
            "enum": ["positive", "negative", "neutral"],
        },
        "summary": {"type": "string"},
    },
    "required": ["sentiment", "summary"],
    "additionalProperties": False,
}

response = client.responses.create(
    model=AI_MODEL,
    input="Review: The study room was booked even though I reserved it.",
    text={
        "format": {
            "type": "json_schema",
            "name": "review",
            "schema": schema,
            "strict": True,
        }
    },
    reasoning={"effort": "none"},
)

print(response.output_text)
data = json.loads(response.output_text)
print(data["sentiment"])
