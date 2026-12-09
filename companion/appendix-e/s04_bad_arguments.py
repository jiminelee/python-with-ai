"""call_tool() that doesn't stop when the model sends bad arguments."""

import json

from library_tools import get_events, get_hours


def call_tool(name: str, arguments: str) -> str:
    try:
        args = json.loads(arguments)
        if name == "get_hours":
            return get_hours(args["day"])
        elif name == "get_events":
            return get_events(args["day"])
    except json.JSONDecodeError:
        return f"Bad arguments for {name}: not valid JSON."
    except KeyError as error:
        return f"Bad arguments for {name}: missing {error}."
    except (TypeError, AttributeError):
        return f"Bad arguments for {name}: wrong value type."
    return f"Unknown tool: {name}"


if __name__ == "__main__":
    print(call_tool("get_hours", '{"day": "Saturday"}'))
    print(call_tool("get_hours", '{"date": "Saturday"}'))
    print(call_tool("get_hours", '{"day": "Saturday"'))
