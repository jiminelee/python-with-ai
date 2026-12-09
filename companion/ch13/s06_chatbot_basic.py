"""A first version of the Chatbot: a memory limit and streaming."""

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
        response = self.client.responses.create(
            model=self.model,
            input=self.messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
        )
        self._remember("assistant", response.output_text)
        return response.output_text

    def stream(self, question: str) -> Iterator[str]:
        self._remember("user", question)
        answer = ""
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
        self._remember("assistant", answer)

    def reset(self) -> None:
        self.messages = []


if __name__ == "__main__":
    from settings import AI_MODEL, client

    bot = Chatbot(client, AI_MODEL, "Answer in one short sentence.")
    for piece in bot.stream("Name one thing a library offers."):
        print(piece, end="", flush=True)
    print()
    print(len(bot.messages), "messages in memory")
