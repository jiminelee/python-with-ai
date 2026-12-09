"""How many tokens did that take? And what happens past the limit?"""

from openai import BadRequestError

from settings import AI_MODEL, client


def count_tokens(text: str) -> int:
    response = client.responses.create(
        model=AI_MODEL,
        input=text,
        max_output_tokens=1,
        reasoning={"effort": "none"},
    )
    return response.usage.input_tokens


for text in ["Hello", "Willow Creek Library", "Les Misérables", "📚📚📚"]:
    print(f"{count_tokens(text):3} tokens: {text}")

notice = "Most items can be borrowed for 21 days. " * 600

try:
    client.responses.create(
        model=AI_MODEL,
        input="Summarize this notice: " + notice,
        reasoning={"effort": "none"},
    )
except BadRequestError as error:
    print("Too long:", error)
