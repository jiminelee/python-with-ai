"""The Section E.4 helper with one more tool: the weather."""

import json

from library_tools import TOOLS, get_events, get_hours
from settings import AI_MODEL, client
from weather import WEATHER_TOOL, get_weather

ALL_TOOLS = TOOLS + [WEATHER_TOOL]
INSTRUCTIONS = (
    "You are the help desk at Willow Creek Library. "
    "Use the tools for hours, events, and weather. "
    "Answer in plain, short sentences. Mention the weather source."
)


def call_tool(name: str, arguments: str) -> str:
    try:
        args = json.loads(arguments)
        if name == "get_hours":
            return get_hours(args["day"])
        elif name == "get_events":
            return get_events(args["day"])
        elif name == "get_weather":
            return get_weather(args["city"])
    except json.JSONDecodeError:
        return f"Bad arguments for {name}: not valid JSON."
    except KeyError as error:
        return f"Bad arguments for {name}: missing {error}."
    except (TypeError, AttributeError):
        return f"Bad arguments for {name}: wrong value type."
    return f"Unknown tool: {name}"


def ask_with_tools(question: str, max_rounds: int = 5) -> str:
    items = [{"role": "user", "content": question}]
    for _ in range(max_rounds):
        response = client.responses.create(
            model=AI_MODEL,
            instructions=INSTRUCTIONS,
            input=items,
            tools=ALL_TOOLS,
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
    question = (
        "I live in Seattle. What's on at the library this Saturday, "
        "and should I bring an umbrella right now?"
    )
    print(ask_with_tools(question))
