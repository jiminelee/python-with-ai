"""Estimate what Library Q&A would cost on gpt-6-luna."""

INPUT_PRICE = 0.10  # dollars per million input tokens
OUTPUT_PRICE = 0.50  # dollars per million output tokens
INPUT_TOKENS = 1_500  # per question
OUTPUT_TOKENS = 100  # per question

input_cost = INPUT_TOKENS * INPUT_PRICE / 1_000_000
output_cost = OUTPUT_TOKENS * OUTPUT_PRICE / 1_000_000
per_question = input_cost + output_cost

print(f"One question: ${per_question:.4f}")
print(f"1,000 questions: ${per_question * 1_000:.2f}")
print(f"Questions for $1: {round(1 / per_question):,}")
