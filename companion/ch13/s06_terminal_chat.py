"""The finished terminal chatbot for Willow Creek Library."""

from chatbot import Chatbot
from settings import AI_MODEL, client

PERSONALITY = (
    "You are the friendly help desk at Willow Creek Library. "
    "Use plain text. Answer in one to three short sentences. "
    "If you don't know a library rule, say so and suggest asking the staff."
)


def main() -> None:
    bot = Chatbot(client, AI_MODEL, PERSONALITY, max_messages=10)
    print("Willow Creek Library help desk. Type 'reset' or 'quit'.")

    while True:
        question = input("\nYou: ").strip()
        if question.lower() == "quit":
            break
        elif question.lower() == "reset":
            bot.reset()
            print("(Starting a new conversation.)")
        elif question:
            print("Helper: ", end="", flush=True)
            for piece in bot.stream(question):
                print(piece, end="", flush=True)
            print()

    print("Bye!")


if __name__ == "__main__":
    main()
