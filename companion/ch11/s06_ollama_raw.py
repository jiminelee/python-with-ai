"""Call the AI with plain HTTP, without the openai library."""

import os

import requests
from dotenv import load_dotenv


def ask_ai_raw(prompt: str) -> str:
    url = os.environ["AI_BASE_URL"].rstrip("/") + "/responses"
    headers = {"Authorization": "Bearer " + os.environ["AI_API_KEY"]}
    body = {
        "model": os.environ["AI_MODEL"],
        "input": prompt,
        "reasoning": {"effort": "none"},
    }
    response = requests.post(url, json=body, headers=headers, timeout=600)
    response.raise_for_status()
    data = response.json()
    return data["output"][0]["content"][0]["text"]


def main() -> None:
    load_dotenv()
    print(ask_ai_raw("What is a library? Answer in one sentence."))


if __name__ == "__main__":
    main()
