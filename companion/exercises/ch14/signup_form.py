"""Exercise 2: turn a free-form sign-up message into a form."""

from pydantic import BaseModel

from settings import AI_MODEL, client


class SignUp(BaseModel):
    name: str
    email: str | None
    wants_newsletter: bool


messages = [
    "Hi, I'm Amara Okafor. Please sign me up! amara@example.com. "
    "And yes, send me the newsletter.",
    "This is José García. I'd like a card, but no emails please.",
]

for message in messages:
    response = client.responses.parse(
        model=AI_MODEL,
        instructions="Fill in the form. Use null if something is missing.",
        input=message,
        text_format=SignUp,
        reasoning={"effort": "none"},
    )
    print(response.output_parsed)
