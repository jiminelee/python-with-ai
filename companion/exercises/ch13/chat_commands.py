"""Exercise 3: a terminal chat with a /history command and a word count."""

from chatbot import Chatbot
from settings import AI_MODEL, client

bot = Chatbot(client, AI_MODEL, "You are a friendly librarian. Be brief.", 6)

while True:
    question = input("You: ").strip()
    if question == "/quit":
        break
    elif question == "/history":
        for message in bot.messages:
            print(f"  {message['role']}: {message['content'][:60]}")
    elif question:
        answer = ""
        for piece in bot.stream(question):
            print(piece, end="", flush=True)
            answer += piece
        print(f"\n({len(answer.split())} words)")
