"""A chatbot with a personality and a memory (from Chapter 9)."""

from openai import OpenAI


class Chatbot:
    def __init__(self, client: OpenAI, model: str, personality: str):
        self.client = client
        self.model = model
        self.personality = personality
        self.messages = []

    def ask(self, question: str) -> str:
        self.messages.append({"role": "user", "content": question})
        response = self.client.responses.create(
            model=self.model,
            input=self.messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
        )
        answer = response.output_text
        self.messages.append({"role": "assistant", "content": answer})
        return answer

    def reset(self) -> None:
        self.messages = []
