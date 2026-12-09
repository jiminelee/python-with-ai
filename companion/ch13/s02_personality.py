"""Same question, three personalities."""

from settings import AI_MODEL, client

QUESTION = "Can I renew a book that someone else has placed a hold on?"
FACTS = "Library rule: items with a hold on them can't be renewed."

personalities = {
    "help desk": "You are a calm, clear library help desk. One sentence.",
    "pirate": "You are a pirate who works at the library. One sentence.",
    "poet": "You answer every question as a short rhyming couplet.",
}

for name, personality in personalities.items():
    response = client.responses.create(
        model=AI_MODEL,
        instructions=personality + " " + FACTS,
        input=QUESTION,
        reasoning={"effort": "none"},
    )
    print(f"[{name}] {response.output_text}\n")
