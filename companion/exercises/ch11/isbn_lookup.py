"""Exercise 1: look up a book by its ISBN."""

import requests

HEADERS = {"User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)"}


def find_by_isbn(isbn: str) -> dict | None:
    url = f"https://openlibrary.org/isbn/{isbn}.json"
    response = requests.get(url, headers=HEADERS, timeout=30)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()


if __name__ == "__main__":
    for isbn in ["9780441172719", "0000000000"]:
        book = find_by_isbn(isbn)
        if book is None:
            print(isbn, "-> not found")
        else:
            print(isbn, "->", book["title"], book.get("number_of_pages"))
