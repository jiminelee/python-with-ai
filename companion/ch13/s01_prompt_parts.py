"""A vague prompt, then the same request with role, context, and format."""

from settings import AI_MODEL, client


def ask(prompt: str, system: str | None = None) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        instructions=system,
        reasoning={"effort": "none"},
    )
    return response.output_text


print(ask("Write about our story time."))

system = "You write short, warm notices for Willow Creek Library."
prompt = """Write a notice about Story Time.

Facts:
- For children ages 2 to 5
- Every Wednesday at 10:30
- No sign-up needed

Format: plain text, two sentences, no emoji."""

print("---")
print(ask(prompt, system))
