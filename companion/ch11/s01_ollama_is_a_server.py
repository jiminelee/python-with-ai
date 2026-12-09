"""Ollama is a server on your own computer. Let's knock on its door."""

import requests

response = requests.get("http://localhost:11434/", timeout=10)
print(response.status_code)
print(response.text)
