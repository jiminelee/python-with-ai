"""Exercise 2: how many different answers at each temperature?"""

from settings import AI_MODEL, client

QUESTION = "Suggest a name for a reading club. Two words only."

for temperature in [0, 0.7, 1.5]:
    answers = set()
    for _ in range(4):
        response = client.responses.create(
            model=AI_MODEL,
            input=QUESTION,
            temperature=temperature,
            reasoning={"effort": "none"},
        )
        answers.add(response.output_text.strip())
    print(f"temperature={temperature}: {len(answers)} different -> {answers}")
