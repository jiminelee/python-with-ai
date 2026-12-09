"""See the headers you send, and how a key travels in a header."""

import requests

headers = {
    "User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)",
    "Authorization": "Bearer my-secret-key",
}
response = requests.get(
    "http://localhost:11434/v1/models", headers=headers, timeout=30
)

for name, value in response.request.headers.items():
    print(f"{name}: {value}")
