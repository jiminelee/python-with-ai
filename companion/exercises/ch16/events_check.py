"""Try the events endpoint from Exercise 1."""

import requests

for day in ["Wednesday", "Monday", "Funday"]:
    response = requests.get(f"http://127.0.0.1:8000/events/{day}", timeout=10)
    print(day, response.status_code, response.json())
