"""Ask two models the same question and compare speed and answers."""

import time

from openai import NotFoundError

from settings import client

QUESTION = (
    "Explain what an API is to someone who has never programmed. "
    "Use one everyday analogy. Keep it under 80 words."
)

for model in ["qwen3.5:4b", "qwen3.5:2b"]:
    start = time.time()
    try:
        response = client.responses.create(
            model=model, input=QUESTION, reasoning={"effort": "none"}
        )
    except NotFoundError:
        print(f"{model} isn't downloaded. Try: ollama pull {model}\n")
    else:
        seconds = time.time() - start
        tokens = response.usage.output_tokens
        print(f"=== {model} ({seconds:.1f}s, {tokens} tokens)")
        print(response.output_text, "\n")
