"""Search Open Library's free, keyless API for books."""

import requests

SEARCH_URL = "https://openlibrary.org/search.json"
HEADERS = {"User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)"}


def search_books(query: str, limit: int = 3) -> list[dict]:
    params = {
        "q": query,
        "fields": "title,author_name,first_publish_year",
        "limit": limit,
    }
    response = requests.get(
        SEARCH_URL, params=params, headers=HEADERS, timeout=30
    )
    response.raise_for_status()
    return response.json()["docs"]


def main() -> None:
    query = input("Search for a book: ").strip()
    for book in search_books(query):
        authors = ", ".join(book.get("author_name", ["unknown author"]))
        year = book.get("first_publish_year", "year unknown")
        print(f"- {book['title']} by {authors} ({year})")


if __name__ == "__main__":
    main()
