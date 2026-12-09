"""Exercise 2: don't ask the AI when the best match is weak."""

from rag import build_store

MIN_SCORE = 0.65

store = build_store()
questions = [
    "Is there a password for the internet?",
    "Do you have parking?",
    "Can kids join any events?",
]
for question in questions:
    best = store.search(question, k=1)[0]
    if best["score"] < MIN_SCORE:
        verdict = "I couldn't find that in the guide."
    else:
        verdict = f"Found it in {best['source']}."
    print(f"{best['score']:.3f}  {question}  ->  {verdict}")
