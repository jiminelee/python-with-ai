"""Keep only the most recent messages so the conversation fits."""


def trim_history(messages: list[dict], max_messages: int = 6) -> list[dict]:
    if len(messages) <= max_messages:
        return messages
    return messages[-max_messages:]


if __name__ == "__main__":
    history = []
    for number in range(1, 6):
        history.append({"role": "user", "content": f"question {number}"})
        history.append({"role": "assistant", "content": f"answer {number}"})

    print(len(history), "messages in the full history")
    for message in trim_history(history):
        print(message["role"], "-", message["content"])
