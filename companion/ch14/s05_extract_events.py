"""Pull structured event data out of a plain-text notice."""

from pydantic import ValidationError

from models import EventList
from settings import AI_MODEL, client

with open("data/events_notice.txt", encoding="utf-8") as file:
    notice = file.read()

try:
    response = client.responses.parse(
        model=AI_MODEL,
        instructions="List every event in the notice. Use only facts in it.",
        input=notice,
        text_format=EventList,
        temperature=0,
        reasoning={"effort": "none"},
    )
    event_list = EventList.model_validate_json(response.output_text)
except ValidationError:
    event_list = None

if event_list is None:
    print("Couldn't read any events from the notice.")
else:
    for event in event_list.events:
        print(f"{event.name}: {event.day} at {event.time} "
              f"(ages: {event.ages})")
