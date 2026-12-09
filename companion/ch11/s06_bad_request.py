"""What the server says when the request is wrong."""

import requests

url = "http://localhost:11434/v1/responses"
for body in [{"input": "hi"}, {"model": "no-such-model", "input": "hi"}]:
    response = requests.post(url, json=body, timeout=60)
    print(response.status_code, response.json()["error"]["message"])
