"""The Chatbot from Chapter 13, copied so this chapter runs on its own."""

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
        self._remember("user", question)
        try:
            response = self.client.responses.create(
                model=self.model,
                input=self.messages,
                instructions=self.personality,
                reasoning={"effort": "none"},
            )
        except Exception:
            self.messages.pop()  # no answer came, so forget the question
            raise
        self._remember("assistant", response.output_text)
        return response.output_text

    def stream(self, question: str) -> Iterator[str]:
        self._remember("user", question)
        answer = ""
        finished = False
        try:
            stream = self.client.responses.create(
                model=self.model,
                input=self.messages,
                instructions=self.personality,
                reasoning={"effort": "none"},
                stream=True,
            )
            for event in stream:
                if event.type == "response.output_text.delta":
                    answer += event.delta
                    yield event.delta
            finished = True
        finally:
            if finished:
                self._remember("assistant", answer)
            else:
                self.messages.pop()  # cut off, so forget the question

    def reset(self) -> None:
        self.messages = []
