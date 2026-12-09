"""Exercise 2: keep a log of every tool call and show it at the end."""

import json

from library_tools import TOOLS, get_events, get_hours
from settings import AI_MODEL, client

log = []


def call_tool(name: str, arguments: str) -> str:
    try:
        args = json.loads(arguments)
        if name == "get_hours":
            result = get_hours(args["day"])
        elif name == "get_events":
            result = get_events(args["day"])
        else:
            result = f"Unknown tool: {name}"
    except (json.JSONDecodeError, KeyError):
        args = arguments
        result = f"Bad arguments for {name}."
    log.append({"tool": name, "args": args, "result": result})
    return result


items = [{"role": "user",
          "content": "When is the library open on Wednesday, and what's on?"}]
for _ in range(5):
    response = client.responses.create(
        model=AI_MODEL, input=items, tools=TOOLS,
        reasoning={"effort": "none"},
    )
    items += response.output
    calls = [i for i in response.output if i.type == "function_call"]
    if not calls:
        print(response.output_text)
        break
    for call in calls:
        items.append({"type": "function_call_output", "call_id": call.call_id,
                      "output": call_tool(call.name, call.arguments)})

print("--- tool log ---")
for entry in log:
    print(entry["tool"], entry["args"], "->", entry["result"])
