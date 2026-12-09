"""Print the streamed answer as it arrives."""

import requests

URL = "http://127.0.0.1:8000/chat/stream"

data = {"session_id": "sam", "message": "Are you open on Sunday?"}
with requests.post(URL, json=data, stream=True, timeout=300) as response:
    response.raise_for_status()
    response.encoding = "utf-8"
    for piece in response.iter_content(chunk_size=None, decode_unicode=True):
        print(piece, end="|", flush=True)
print()
