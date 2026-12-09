"""Get the answer piece by piece as the model writes it."""

from collections.abc import Iterator

from settings import AI_MODEL, client

stream = client.responses.create(
    model=AI_MODEL,
    input="Describe a quiet reading room in three sentences.",
    reasoning={"effort": "none"},
    stream=True,
)

for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
print()

def first_try(prompt: str) -> str:
    stream = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        reasoning={"effort": "none"},
        stream=True,
    )
    for event in stream:
        if event.type == "response.output_text.delta":
            return event.delta  # leaves the function on the first piece
    return ""


print(repr(first_try("Describe a quiet reading room in three sentences.")))

def hand_out(titles: list[str]) -> Iterator[str]:
    for title in titles:
        print(f"  (finding {title})")
        yield title


for book in hand_out(["Dune", "Matilda", "Holes"]):
    print("Got", book)

def stream_answer(prompt: str, system: str | None = None) -> Iterator[str]:
    stream = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        instructions=system,
        reasoning={"effort": "none"},
        stream=True,
    )
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta


if __name__ == "__main__":
    print("---")
    for piece in stream_answer(
        "Name three things to do at a library. One short line each."
    ):
        print(piece, end="", flush=True)
    print()
