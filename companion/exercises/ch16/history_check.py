"""Exercises 2 and 3: chat, read the history, then send a long message."""

import requests

BASE = "http://127.0.0.1:8000"

data = {"session_id": "sam", "message": "Do you have study rooms?"}
print(requests.post(f"{BASE}/chat", json=data, timeout=300).json())
print(requests.get(f"{BASE}/history/sam", timeout=10).json())
print(requests.get(f"{BASE}/history/nobody", timeout=10).status_code)

data = {"session_id": "sam", "message": "a" * 600}
response = requests.post(f"{BASE}/chat", json=data, timeout=10)
print(response.status_code, response.json()["detail"][0]["msg"])
