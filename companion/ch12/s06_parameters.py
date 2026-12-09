"""Temperature: how adventurous the model's word choices are."""

from settings import AI_MODEL, client

QUESTION = "Suggest a name for the library cat. One word only."

for temperature in [0, 0, 1.0, 1.0]:
    response = client.responses.create(
        model=AI_MODEL,
        input=QUESTION,
        temperature=temperature,
        reasoning={"effort": "none"},
    )
    print(f"temperature={temperature}: {response.output_text}")

limit = 20
response = client.responses.create(
    model=AI_MODEL,
    input="Describe Willow Creek Library in about 100 words.",
    max_output_tokens=limit,
    reasoning={"effort": "none"},
)
print(response.output_text)
print("status:", response.status)

cut_off = (
    response.status == "incomplete"
    or response.usage.output_tokens >= limit
)
print("Cut off?", cut_off)
