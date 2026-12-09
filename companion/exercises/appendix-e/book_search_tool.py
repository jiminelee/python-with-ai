"""Exercise 1: give the assistant a book-search tool (Open Library, Ch. 11)."""

import json

import requests

from settings import AI_MODEL, client

HEADERS = {"User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)"}

SEARCH_TOOL = {
    "type": "function",
    "name": "search_books",
    "description": "Search for books by title or author. Returns up to 3.",
    "parameters": {
        "type": "object",
        "properties": {"query": {"type": "string"}},
        "required": ["query"],
        "additionalProperties": False,
    },
}


def search_books(query: str) -> str:
    try:
        response = requests.get(
            "https://openlibrary.org/search.json",
            params={"q": query, "fields": "title,author_name", "limit": 3},
            headers=HEADERS,
            timeout=30,
        )
        response.raise_for_status()
        return json.dumps(response.json()["docs"])
    except (requests.RequestException, KeyError) as error:
        return f"Book search failed ({type(error).__name__})."


items = [{"role": "user", "content": "Find me books by Octavia Butler."}]
response = client.responses.create(
    model=AI_MODEL, input=items, tools=[SEARCH_TOOL],
    reasoning={"effort": "none"},
)
items += response.output
calls = [item for item in response.output if item.type == "function_call"]
if not calls:
    print(response.output_text)
else:
    for call in calls:
        if call.name != "search_books":
            result = f"Unknown tool: {call.name}"
        else:
            try:
                query = json.loads(call.arguments)["query"]
                result = search_books(query)
            except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
                result = "Bad arguments for search_books."
        print("  (search_books ->", result[:80], "...)")
        items.append({"type": "function_call_output",
                      "call_id": call.call_id, "output": result})
    final = client.responses.create(
        model=AI_MODEL, input=items,
        reasoning={"effort": "none"},
    )
    print(final.output_text)
