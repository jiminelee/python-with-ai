"""The same question with three reasoning settings."""

import time

from settings import AI_MODEL, client

QUESTION = (
    "A library lends books for 21 days and allows two renewals of "
    "21 days each. What is the longest time someone can keep a book? "
    "Answer in one sentence."
)

for effort in ["none", "low", "medium"]:
    start = time.time()
    response = client.responses.create(
        model=AI_MODEL,
        input=QUESTION,
        reasoning={"effort": effort},
    )
    seconds = time.time() - start
    details = response.usage.output_tokens_details
    reasoning = details.reasoning_tokens if details else 0
    print(f"[{effort}] {seconds:.1f}s, "
          f"{reasoning} reasoning tokens")
    print("  ", response.output_text)
