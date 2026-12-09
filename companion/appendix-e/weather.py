"""Current weather from Open-Meteo (free for non-commercial use, no key).

Weather data by Open-Meteo.com (CC BY 4.0).
"""

import json

import requests

WEATHER_WORDS = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 71: "light snow",
    73: "snow", 80: "light rain showers", 81: "rain showers",
    82: "heavy rain showers", 95: "thunderstorm",
}


def find_place(city: str) -> dict | None:
    """Look up coordinates. Returns None if not found, or an error dict."""
    place = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=30,
    ).json()
    if place.get("error"):
        return place
    if not place.get("results"):
        return None
    return place["results"][0]


def get_weather(city: str) -> str:
    try:
        spot = find_place(city)
        if spot is None:
            return f"I couldn't find a place called {city}."
        if spot.get("error"):
            reason = spot.get("reason", "unknown error")
            return f"The geocoding service said: {reason}"

        data = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": spot["latitude"],
                "longitude": spot["longitude"],
                "current": "temperature_2m,precipitation,weather_code",
            },
            timeout=30,
        ).json()
    except requests.RequestException as error:
        return f"Couldn't reach the weather service ({type(error).__name__})."
    if data.get("error"):
        reason = data.get("reason", "unknown error")
        return f"The weather service said: {reason}"

    try:
        weather = data["current"]
        country = spot.get("country_code", "")
        place_label = (
            f"{spot['name']}, {country}" if country else spot["name"]
        )
        return json.dumps({
            "place": place_label,
            "temperature_c": weather["temperature_2m"],
            "precipitation_mm": weather["precipitation"],
            "sky": WEATHER_WORDS.get(weather["weather_code"], "unknown"),
            "source": "Weather data by Open-Meteo.com",
        })
    except KeyError:
        return "The weather service returned an unexpected format."


WEATHER_TOOL = {
    "type": "function",
    "name": "get_weather",
    "description": "Get the current weather in a city.",
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string", "description": "City name"}},
        "required": ["city"],
        "additionalProperties": False,
    },
}

if __name__ == "__main__":
    print(get_weather("Seattle"))
