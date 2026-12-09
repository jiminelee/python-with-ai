"""Analyze every review in a file and count the results."""

from models import Review
from s03_pydantic import analyze_review


def makes_sense(review: Review) -> bool:
    if review.sentiment == "positive":
        return review.score >= 3
    if review.sentiment == "negative":
        return review.score <= 3
    return True


counts = {"positive": 0, "negative": 0, "neutral": 0}

with open("data/reviews.txt", encoding="utf-8") as file:
    reviews = file.read().splitlines()

for text in reviews:
    if not text.strip():
        continue
    review = analyze_review(text)
    if review is None:
        continue
    counts[review.sentiment] += 1
    print(f"{review.score}/5 {review.sentiment:8} {text}")
    if not makes_sense(review):
        print("   ^ Sentiment and score don't agree. Check by hand.")

print(counts)
