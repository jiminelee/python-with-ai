"""Read an event poster (an image) and get structured data back."""

import base64

from models import Event
from settings import AI_MODEL, client

with open("data/book_club_poster.png", "rb") as file:
    image = base64.b64encode(file.read()).decode("utf-8")

response = client.responses.parse(
    model=AI_MODEL,
    input=[
        {
            "role": "user",
            "content": [
                {"type": "input_text", "text": "Read the event poster."},
                {
                    "type": "input_image",
                    "image_url": f"data:image/png;base64,{image}",
                },
            ],
        }
    ],
    text_format=Event,
    temperature=0,
    reasoning={"effort": "none"},
)
print(response.output_parsed)
