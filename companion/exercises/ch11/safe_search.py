"""Exercise 2: a search that explains what went wrong."""

import requests

HEADERS = {"User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)"}


def safe_search(query: str, base_url: str = "https://openlibrary.org") -> str:
    try:
        response = requests.get(
            base_url + "/search.json",
            params={"q": query, "fields": "title", "limit": 1},
            headers=HEADERS,
            timeout=10,
        )
        response.raise_for_status()
    except requests.Timeout:
        return "The server took too long to answer."
    except requests.ConnectionError:
        return "Couldn't connect. Check your internet connection."
    except requests.HTTPError as error:
        return f"The server said no: {error}"
    docs = response.json()["docs"]
    if not docs:
        return "No books found."
    return docs[0]["title"]


if __name__ == "__main__":
    print(safe_search("matilda"))
    print(safe_search("matilda", base_url="http://localhost:11999"))
