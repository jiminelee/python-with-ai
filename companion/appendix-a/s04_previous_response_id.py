"""Let OpenAI remember the conversation with previous_response_id."""
# Ollama doesn't support this.

from settings import AI_MODEL, client

first = client.responses.create(
    model=AI_MODEL,
    input="Recommend one classic children's novel. Reply with only the title.",
)
print("First:", first.output_text)

second = client.responses.create(
    model=AI_MODEL,
    previous_response_id=first.id,
    input="Who wrote it? Reply with only the name.",
)
print("Second:", second.output_text)
