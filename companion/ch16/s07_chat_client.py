"""A terminal chat that talks to our own server, not to the AI."""

import uuid

import requests

SERVER = "http://127.0.0.1:8000"


def ask(session_id: str, question: str) -> None:
    data = {"session_id": session_id, "message": question}
    with requests.post(
        SERVER + "/chat/stream", json=data, stream=True, timeout=300
    ) as response:
        response.raise_for_status()
        response.encoding = "utf-8"
        for piece in response.iter_content(
            chunk_size=None, decode_unicode=True
        ):
            print(piece, end="", flush=True)
    print()


def main() -> None:
    session_id = str(uuid.uuid4())
    print("Ask the help desk. Type 'reset' to start over, Enter to quit.")
    while True:
        question = input("You: ").strip()
        if not question:
            break
        if question == "reset":
            try:
                res = requests.post(
                    SERVER + "/reset/" + session_id, timeout=10
                )
                res.raise_for_status()
                print("(Starting over.)")
            except requests.RequestException as error:
                print(f"(Something went wrong: {error})")
            continue
        print("Help desk: ", end="", flush=True)
        try:
            ask(session_id, question)
        except requests.RequestException as error:
            print(f"\n(Something went wrong: {error})")


if __name__ == "__main__":
    main()
