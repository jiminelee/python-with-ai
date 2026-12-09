"""Exercise 1: one job at a time. First translate, then summarize."""

from settings import AI_MODEL, client

NOTICE = (
    "La biblioteca está cerrada el 1 de enero. "
    "Los demás días, el horario normal se mantiene."
)


def ask(prompt: str) -> str:
    response = client.responses.create(
        model=AI_MODEL, input=prompt, temperature=0,
        reasoning={"effort": "none"},
    )
    return response.output_text.strip()


english = ask("Translate into English. Reply with only the translation.\n\n"
              + NOTICE)
print("Step 1:", english)
summary = ask("Summarize in at most eight words:\n\n" + english)
print("Step 2:", summary)
