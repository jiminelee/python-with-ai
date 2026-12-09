"""Run the function the model asked for, then send the result back."""

import json

from library_tools import TOOLS, get_events, get_hours
from settings import AI_MODEL, client

INSTRUCTIONS = (
    "You are the help desk at Willow Creek Library. "
    "Use the tools for hours and events. Answer in plain, short sentences."
)


def call_tool(name: str, arguments: str) -> str:
    args = json.loads(arguments)
    if name == "get_hours":
        return get_hours(args["day"])
    elif name == "get_events":
        return get_events(args["day"])
    return f"Unknown tool: {name}"


def ask_with_tools(question: str) -> str:
    items = [{"role": "user", "content": question}]
    response = client.responses.create(
        model=AI_MODEL,
        instructions=INSTRUCTIONS,
        input=items,
        tools=TOOLS,
        reasoning={"effort": "none"},
    )
    items += response.output

    calls = [item for item in response.output
             if item.type == "function_call"]
    if not calls:
        return response.output_text

    for item in calls:
        result = call_tool(item.name, item.arguments)
        print(f"  (tool {item.name}{item.arguments} -> {result})")
        items.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": result,
        })

    final = client.responses.create(
        model=AI_MODEL,
        instructions=INSTRUCTIONS,
        input=items,
        reasoning={"effort": "none"},
    )
    return final.output_text


if __name__ == "__main__":
    print(ask_with_tools("Is the library open on Sunday?"))
    print(ask_with_tools("How late is the library open on Friday?"))
