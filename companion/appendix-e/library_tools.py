"""Plain Python functions the AI will be allowed to use."""

HOURS = {
    "monday": "9:00-20:00",
    "tuesday": "9:00-20:00",
    "wednesday": "9:00-20:00",
    "thursday": "9:00-20:00",
    "friday": "9:00-17:00",
    "saturday": "9:00-17:00",
    "sunday": "closed",
}

EVENTS = [
    {"name": "Story Time", "day": "wednesday", "time": "10:30"},
    {"name": "Teen Code Club", "day": "saturday", "time": "14:00"},
    {"name": "Book Club", "day": "thursday", "time": "18:30 (first Thursday)"},
]


def get_hours(day: str) -> str:
    hours = HOURS.get(day.strip().lower())
    if hours is None:
        return f"Unknown day: {day}"
    return f"{day}: {hours}. Closed on January 1."


def get_events(day: str) -> str:
    day = day.strip().lower()
    found = [event for event in EVENTS if event["day"] == day]
    if not found:
        return f"No regular events on {day}."
    lines = [f"{event['name']} at {event['time']}" for event in found]
    return "; ".join(lines)


TOOLS = [
    {
        "type": "function",
        "name": "get_hours",
        "description": "Get Willow Creek Library's opening hours for a day.",
        "parameters": {
            "type": "object",
            "properties": {
                "day": {"type": "string", "description": "e.g. Monday"},
            },
            "required": ["day"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "get_events",
        "description": "List Willow Creek Library's regular events on a day.",
        "parameters": {
            "type": "object",
            "properties": {
                "day": {"type": "string", "description": "e.g. Saturday"},
            },
            "required": ["day"],
            "additionalProperties": False,
        },
    },
]
