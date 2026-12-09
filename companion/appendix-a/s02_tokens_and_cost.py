"""How many tokens did one answer use, and about how much did it cost?"""

from settings import AI_MODEL, client

# Dollars per 1 million tokens, from OpenAI's pricing page.
# Check the page before you trust these numbers: prices change.
INPUT_PRICE = 0.10
OUTPUT_PRICE = 0.50

response = client.responses.create(
    model=AI_MODEL,
    input="In two sentences, why do libraries lend books for free?",
)
usage = response.usage
details = usage.output_tokens_details
reasoning = details.reasoning_tokens if details else 0

print(response.output_text)
print("Input tokens:", usage.input_tokens)
print("Output tokens:", usage.output_tokens, f"({reasoning} for reasoning)")

cost = (usage.input_tokens * INPUT_PRICE
        + usage.output_tokens * OUTPUT_PRICE) / 1_000_000
print(f"About ${cost:.6f}")
print(f"About ${cost * 1000:.2f} for 1,000 questions like this")
