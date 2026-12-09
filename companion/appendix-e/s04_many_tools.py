"""Two tools, and a loop that keeps going until the model is done."""

import json

from library_tools import TOOLS, get_events, get_hours
from settings import AI_MODEL, client

INSTRUCTIONS = (
    "You are the help desk at Willow Creek Library. "
    "Use the tools for hours and events. "
    "Answer in plain, short sentences."
)


def call_tool(name: str, arguments: str) -> str:
    args = json.loads(arguments)
    if name == "get_hours":
        return get_hours(args["day"])
    elif name == "get_events":
        return get_events(args["day"])
    return f"Unknown tool: {name}"


def ask_with_tools(question: str, max_rounds: int = 5) -> str:
    items = [{"role": "user", "content": question}]
    for _ in range(max_rounds):
        response = client.responses.create(
            model=AI_MODEL,
            instructions=INSTRUCTIONS,
            input=items,
            tools=TOOLS,
            reasoning={"effort": "none"},
        )
        items += response.output
        calls = [i for i in response.output if i.type == "function_call"]
        if not calls:
            return response.output_text
        for call in calls:
            result = call_tool(call.name, call.arguments)
            print(f"  (tool {call.name}{call.arguments})")
            items.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": result,
            })
    return "Sorry, that took too many steps."


if __name__ == "__main__":
    question = "When is the library open on Saturday, and what's on?"
    print(ask_with_tools(question))
