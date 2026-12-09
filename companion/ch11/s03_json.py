"""Look at the raw JSON before picking values out of it."""

import json

import requests

response = requests.get(
    "https://openlibrary.org/search.json",
    params={"q": "dune", "fields": "title,first_publish_year", "limit": 2},
    timeout=30,
)
response.raise_for_status()
print(response.url)
print(response.headers.get("Content-Type"))

data = response.json()
print(type(data))
print(json.dumps(data["docs"], indent=2))
print("First result:", data["docs"][0]["title"])
