"""Chat with the Willow Creek Library helper in the terminal."""

import os

from dotenv import load_dotenv
from openai import OpenAI

from chatbot import Chatbot

PERSONALITY = (
    "You are the help desk at Willow Creek Library. "
    "Use plain text. Answer in one to three short sentences."
)


def main() -> None:
    load_dotenv()
    client = OpenAI(
        base_url=os.environ["AI_BASE_URL"], api_key=os.environ["AI_API_KEY"]
    )
    bot = Chatbot(client, os.environ["AI_MODEL"], PERSONALITY)

    print("Ask me anything. Type 'quit' to stop.")
    while True:
        question = input("You: ").strip()
        if question.lower() == "quit":
            break
        if question:
            print("Helper:", bot.ask(question))
    print("Bye!")


if __name__ == "__main__":
    main()
