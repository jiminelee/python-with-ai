"""Free-form answers are hard for a program to use."""

from settings import AI_MODEL, client

review = "The study room was booked even though I reserved it."
response = client.responses.create(
    model=AI_MODEL,
    input="Is this review positive or negative? " + review,
    reasoning={"effort": "none"},
)
answer = response.output_text
print(answer)
print("---")
print("'positive' in answer:", "positive" in answer)
print("'negative' in answer:", "negative" in answer)
