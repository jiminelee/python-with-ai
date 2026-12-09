"""Exercise 3: give the AI real facts before it writes a staff pick card."""

import os

import requests
from dotenv import load_dotenv

HEADERS = {"User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)"}


def book_facts(title: str) -> str:
    response = requests.get(
        "https://openlibrary.org/search.json",
        params={
            "title": title,
            "fields": "title,author_name,first_publish_year,subject",
            "limit": 1,
        },
        headers=HEADERS,
        timeout=30,
    )
    response.raise_for_status()
    book = response.json()["docs"][0]
    subjects = ", ".join(book.get("subject", [])[:5])
    return (
        f"Title: {book['title']}. Author: {', '.join(book['author_name'])}. "
        f"First published: {book['first_publish_year']}. Subjects: {subjects}."
    )


def ask_ai_raw(prompt: str, system: str) -> str:
    response = requests.post(
        os.environ["AI_BASE_URL"] + "responses",
        json={
            "model": os.environ["AI_MODEL"],
            "input": prompt,
            "instructions": system,
            "reasoning": {"effort": "none"},
        },
        headers={"Authorization": "Bearer " + os.environ["AI_API_KEY"]},
        timeout=600,
    )
    response.raise_for_status()
    return response.json()["output"][0]["content"][0]["text"]


if __name__ == "__main__":
    load_dotenv()
    facts = book_facts("Pride and Prejudice")
    print(facts)
    system = "Use only the facts given. Plain text. Two sentences."
    prompt = "Write a staff pick card from these facts: " + facts
    print(ask_ai_raw(prompt, system))
