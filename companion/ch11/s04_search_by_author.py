"""Read the API docs, then use what they offer: author search, newest first."""

import requests

from s04_search_books import HEADERS, SEARCH_URL

params = {
    "author": "Octavia Butler",
    "sort": "new",
    "fields": "title,first_publish_year",
    "limit": 3,
}
response = requests.get(
    SEARCH_URL, params=params, headers=HEADERS, timeout=30
)
response.raise_for_status()

for book in response.json()["docs"]:
    year = book.get("first_publish_year", "year unknown")
    print(f"{year}  {book['title']}")
