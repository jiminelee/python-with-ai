"""Exercise 3: read-only tools run on their own; anything else asks first."""

import json

from library_tools import get_events, get_hours

READ_ONLY = {"get_hours", "get_events"}


def run_tool(name: str, arguments: str) -> str:
    try:
        args = json.loads(arguments)
    except json.JSONDecodeError:
        return f"Bad arguments for {name}."
    if name not in READ_ONLY:
        answer = input(f"The assistant wants to run {name} {args}. OK? (y/n) ")
        if answer.strip().lower() not in ("y", "yes"):
            return "The member said no."
    try:
        if name == "get_hours":
            return get_hours(args["day"])
        elif name == "get_events":
            return get_events(args["day"])
    except (KeyError, TypeError, AttributeError):
        return f"Bad arguments for {name}."
    return f"{name} isn't available in this exercise."


print(run_tool("get_hours", '{"day": "Monday"}'))
print(run_tool("cancel_hold", '{"title": "Dune"}'))
