"""Keep a conversation on OpenAI's side with the Conversations API."""
# Ollama doesn't support this.

from settings import AI_MODEL, client

conversation = client.conversations.create()
print("Conversation:", conversation.id)

questions = [
    "Recommend one classic children's novel. Reply with only the title.",
    "Who wrote it? Reply with only the name.",
]
for question in questions:
    response = client.responses.create(
        model=AI_MODEL,
        input=[{"role": "user", "content": question}],
        conversation=conversation.id,
    )
    print("You:", question)
    print("AI:", response.output_text)
