"""Small models do better with examples and one job at a time."""

from settings import AI_MODEL, client

COMMENTS = [
    "Story Time was the highlight of our week!",
    "The study room was booked even though I reserved it.",
    "The Wi-Fi works.",
]


def ask(prompt: str) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        temperature=0,
        reasoning={"effort": "none"},
    )
    return response.output_text.strip()


for comment in COMMENTS:
    print(repr(ask("Is this comment positive or negative? " + comment)))

FEW_SHOT = """Label each library comment as positive, negative, or neutral.
Answer with one word.

Comment: The new mystery shelf is wonderful.
Label: positive

Comment: Nobody answered the phone at the help desk.
Label: negative

Comment: The library opens at nine.
Label: neutral

"""

print("---")
for comment in COMMENTS:
    prompt = FEW_SHOT + f"Comment: {comment}\nLabel:"
    print(repr(ask(prompt)))
