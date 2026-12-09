"""Exercise 3: a help desk you can type questions into."""

from rag import answer, build_store

store = build_store()
print("Ask about Willow Creek Library. Press Enter on an empty line to quit.")
while True:
    question = input("You: ").strip()
    if question == "":
        break
    result = answer(store, question)
    print("Help desk:", result["answer"])
    print("Sources:", ", ".join(result["sources"]))
print("Goodbye!")
