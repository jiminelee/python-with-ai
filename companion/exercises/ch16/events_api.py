"""Exercise 1: an endpoint that lists the events on a given day."""

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Willow Creek Library Events")

EVENTS = {
    "wednesday": ["Story Time (ages 2 to 5) at 10:30"],
    "thursday": ["Book Club at 18:30 (first Thursday of the month)"],
    "saturday": ["Teen Code Club at 14:00"],
}
DAYS = ["monday", "tuesday", "wednesday", "thursday",
        "friday", "saturday", "sunday"]


@app.get("/events/{day}")
def events(day: str) -> dict:
    day = day.lower()
    if day not in DAYS:
        raise HTTPException(status_code=404, detail=f"No such day: {day}")
    return {"day": day, "events": EVENTS.get(day, [])}
