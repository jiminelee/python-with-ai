"""The Chatbot from Chapter 9, now with a memory limit and streaming."""

from collections.abc import Iterator

from openai import OpenAI


class Chatbot:
    def __init__(
        self,
        client: OpenAI,
        model: str,
        personality: str,
        max_messages: int = 20,
    ):
        self.client = client
        self.model = model
        self.personality = personality
        self.max_messages = max_messages
        self.messages = []

    def _remember(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        self.messages = self.messages[-self.max_messages:]

    def ask(self, question: str) -> str:
        # Build a temporary list so a failed call leaves self.messages alone.
        messages = self.messages + [{"role": "user", "content": question}]
        response = self.client.responses.create(
            model=self.model,
            input=messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
        )
        self._remember("user", question)
        self._remember("assistant", response.output_text)
        return response.output_text

    def stream(self, question: str) -> Iterator[str]:
        messages = self.messages + [{"role": "user", "content": question}]
        answer = ""
        stream = self.client.responses.create(
            model=self.model,
            input=messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
            stream=True,
        )
        for event in stream:
            if event.type == "response.output_text.delta":
                answer += event.delta
                yield event.delta
        # Save both turns only after the full answer finishes.
        self._remember("user", question)
        self._remember("assistant", answer)

    def reset(self) -> None:
        self.messages = []
