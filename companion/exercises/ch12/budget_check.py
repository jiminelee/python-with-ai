"""Exercise 1: will this conversation still fit in the context window?"""

from settings import AI_MODEL, client

CONTEXT_LIMIT = 4096
messages = []

for question in [
    "Name a classic novel. Only the title.",
    "Who wrote it? Only the name.",
    "In what year was it published? Only the year.",
]:
    messages.append({"role": "user", "content": question})
    response = client.responses.create(
        model=AI_MODEL, input=messages, reasoning={"effort": "none"}
    )
    messages.append({"role": "assistant", "content": response.output_text})
    used = response.usage.total_tokens
    print(f"'{response.output_text}': {used} of {CONTEXT_LIMIT} tokens used")
