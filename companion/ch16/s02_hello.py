"""Your first API server: two endpoints."""

from fastapi import FastAPI, HTTPException

app = FastAPI()

HOURS = {
    "monday": "9:00 to 20:00",
    "tuesday": "9:00 to 20:00",
    "wednesday": "9:00 to 20:00",
    "thursday": "9:00 to 20:00",
    "friday": "9:00 to 17:00",
    "saturday": "9:00 to 17:00",
    "sunday": "closed",
}


@app.get("/hello")
def hello() -> dict:
    return {"message": "Hello from Willow Creek Library"}


@app.get("/hours/{day}")
def hours(day: str) -> dict:
    day = day.lower()
    if day not in HOURS:
        raise HTTPException(status_code=404, detail=f"No such day: {day}")
    return {"day": day, "hours": HOURS[day]}
