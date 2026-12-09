"""Call our own API from Python, the way Chapter 11 called Open Library."""

import requests

URL = "http://127.0.0.1:8000/chat"

questions = ["Do you have e-books?", "How many can I borrow at once?"]
for question in questions:
    data = {"session_id": "sam", "message": question}
    response = requests.post(URL, json=data, timeout=300)
    response.raise_for_status()
    result = response.json()
    print("You:", question)
    print("Help desk:", result["reply"])
    print("Messages remembered:", result["remembered"])
