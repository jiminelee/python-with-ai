# Appendix E: Tool Calling

> **Optional bonus chapter.** You can read this appendix any time after [Chapter 14](ch14-structured-output.md)—nothing in Chapters 15 through 20 depends on it. Come back whenever you're ready to let an AI run your own code, the foundation of AI agents.

The library chatbot in [Chapter 13](ch13-prompts-and-conversations.md) made up a loan period of "two weeks," because it didn't know our library's rules. But some of that information we already have as data. You stored the opening hours in a dictionary in [Chapter 5](ch05-dictionaries-and-data-structures.md), and the events in a list. If the AI could look at that data itself, it wouldn't have to make anything up.

There's a way. You let the AI use functions you wrote. When someone asks about opening hours, the AI asks your code, "Please run the opening hours function." Your code runs the function and hands over the result, and the AI answers from that result.

This is called **tool calling**. You can make tools for information from the outside world, like the weather, and for jobs that change something, like renewing a loan. So you'll also learn how to keep the AI from doing anything it shouldn't.

Here's what you'll learn:

- What tool calling is and how it flows
- How to define a tool
- How to send a function's result back to the AI
- How to handle several tools
- How to build a helper connected to a public weather API
- How to ask a person before running a tool

The examples for this appendix are in `companion/appendix-e/`. Set it up the way [Appendix F](appendix-f-chapter-setup.md) describes. In short, open the folder in VS Code, make and activate a virtual environment, and install `requirements.txt`. Then copy `.env.example` to `.env` and pick the `.venv` Python.

The weather examples need an internet connection.

## E.1 How Tool Calling Works {#sE-1}

Let's clear up a common misunderstanding first. The AI doesn't run your functions itself. The most it does is ask: "Please run this function with these arguments." Running it is always your code's job. That means you get to decide what runs, and whether it's allowed to run at all.

Here's how it flows:

```mermaid
sequenceDiagram
    participant U as Member
    participant C as Your code
    participant M as AI model
    U->>C: "Is the library open on Sunday?"
    C->>M: question + list of tools
    M-->>C: "Run get_hours(day='Sunday')"
    C->>C: runs get_hours("Sunday")
    C->>M: result: "Sunday: closed..."
    M-->>C: "The library is closed on Sunday."
    C-->>U: answer
```
*Figure E-1: How tool calling flows. The model doesn't run the function. It only asks, and your code runs it and sends back the result.*

1. You send the question along with a list that says "here are the tools you can use."
2. If the model decides it needs a tool, it sends back a request to call one instead of an answer. The request says which tool to call and with which arguments.
3. Your code runs that function.
4. You send the result back to the model.
5. The model reads the result and writes the answer for the person.

You'll build this flow in code, one step at a time. In [Section E.2](appendix-e-tool-calling.md#sE-2), you'll define tools and get a request from the model (step 2). In [Section E.3](appendix-e-tool-calling.md#sE-3), you'll send back the result (steps 3 to 5) and get an answer.

## E.2 Defining Tools {#sE-2}

A tool has two parts: the **Python function** that does the actual work, and the **tool definition** that describes that function to the model.

Start with the functions. `library_tools.py` has two ordinary functions that tell you the opening hours and the events. The information is the same Willow Creek Library information you used in Chapters 5 and 7.

```{.python filename="library_tools.py"}
"""Plain Python functions the AI will be allowed to use."""

HOURS = {
    "monday": "9:00-20:00",
    "tuesday": "9:00-20:00",
    "wednesday": "9:00-20:00",
    "thursday": "9:00-20:00",
    "friday": "9:00-17:00",
    "saturday": "9:00-17:00",
    "sunday": "closed",
}

EVENTS = [
    {"name": "Story Time", "day": "wednesday", "time": "10:30"},
    {"name": "Teen Code Club", "day": "saturday", "time": "14:00"},
    {"name": "Book Club", "day": "thursday", "time": "18:30 (first Thursday)"},
]


def get_hours(day: str) -> str:
    hours = HOURS.get(day.strip().lower())
    if hours is None:
        return f"Unknown day: {day}"
    return f"{day}: {hours}. Closed on January 1."


def get_events(day: str) -> str:
    day = day.strip().lower()
    found = [event for event in EVENTS if event["day"] == day]
    if not found:
        return f"No regular events on {day}."
    lines = [f"{event['name']} at {event['time']}" for event in found]
    return "; ".join(lines)
```

The day the AI passes in might be `"Sunday"` or `"sunday"`. So, as in [Chapter 7](ch07-strings-and-files.md), the code cleans it up with `.strip().lower()` and looks it up with `get()` from [Chapter 5](ch05-dictionaries-and-data-structures.md). Whatever happens, the functions return their result as text, because text is what the model reads.

Now here are the tool definitions that describe these functions to the model:

```{.python filename="library_tools.py"}
TOOLS = [
    {
        "type": "function",
        "name": "get_hours",
        "description": "Get Willow Creek Library's opening hours for a day.",
        "parameters": {
            "type": "object",
            "properties": {
                "day": {"type": "string", "description": "e.g. Monday"},
            },
            "required": ["day"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "get_events",
        "description": "List Willow Creek Library's regular events on a day.",
        "parameters": {
            "type": "object",
            "properties": {
                "day": {"type": "string", "description": "e.g. Saturday"},
            },
            "required": ["day"],
            "additionalProperties": False,
        },
    },
]
```

A tool definition is a dictionary, and it reuses the JSON schema from [Chapter 14](ch14-structured-output.md).

- `"name"`: The tool's name. The model calls the tool by this name.
- `"description"`: What the tool does. The model reads this to decide when to use the tool, so keep it short and clear, and say what the tool returns.
- `"parameters"`: The shape of the arguments, as a JSON schema. `day` is a string, and the description includes an example.

This format follows the tool calling guide in OpenAI's documentation, and Ollama accepts the same format. However, at the time of writing, Ollama doesn't support `tool_choice`, the parameter that forces a model to use a particular tool. Whether to use a tool is up to the model. So you have to steer it toward using tools well with the tool descriptions and the system prompt.

### Handing the Model a Tool

Now let's give the model the tools. Pass the list of tool definitions to `create()` with `tools=`. We'll ask whether the library is open on Sunday and see what the model sends back.

```{.python filename="s02_first_tool_call.py"}
"""Give the model a tool and see what it sends back."""

from library_tools import TOOLS
from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    input="Is the library open on Sunday?",
    tools=TOOLS,
    reasoning={"effort": "none"},
)

for item in response.output:
    print(item.type)
    if item.type == "function_call":
        print("  name:", item.name)
        print("  arguments:", item.arguments)
        print("  call_id:", item.call_id)
print("output_text:", repr(response.output_text))
```

```
python s02_first_tool_call.py
```

```
function_call
  name: get_hours
  arguments: {"day":"Sunday"}
  call_id: call_y8pste6l
output_text: ''
```

This is step 2 in the figure from [Section E.1](appendix-e-tool-calling.md#sE-1): the model's request. The `output` list in the response, which you saw in [Chapter 12](ch12-openai-compatible-api-basics.md), holds a `function_call` this time instead of a `message`. The model is asking, "To find the Sunday hours, please call `get_hours` with `day="Sunday"`." That's why `output_text` is empty. It hasn't written an answer yet.

- `name` is the name of the tool to call.
- `arguments` holds the arguments. Remember that it's a JSON string, not a dictionary. You have to convert it with `json.loads()` from [Chapter 7](ch07-strings-and-files.md).
- `call_id` is the request's unique ID. When you send back the result, you use it to say "this is the result for that request."

### Shortcut: Making Tool Definitions with Pydantic

> **You can skip this subsection.** Nothing else in this appendix uses it. It shows a shortcut you may meet in other people's code.

The `"parameters"` in a tool definition is the JSON schema you saw in [Chapter 14](ch14-structured-output.md). That means you can build it from a Pydantic model, too, the way you did in [Chapter 14](ch14-structured-output.md). The `openai` library's `pydantic_responses_function_tool()` turns a Pydantic model into a tool definition. The class's docstring becomes the tool's description, and its fields become the arguments.

```{.python filename="s02_pydantic_tool.py"}
"""Make a tool definition from a Pydantic model."""

from openai import pydantic_responses_function_tool
from pydantic import BaseModel, Field

from settings import AI_MODEL, client


class GetHours(BaseModel):
    """Get Willow Creek Library's opening hours for a day."""

    day: str = Field(description="e.g. Monday")


hours_tool = pydantic_responses_function_tool(GetHours, name="get_hours")

response = client.responses.parse(
    model=AI_MODEL,
    input="Is the library open on Sunday?",
    tools=[hours_tool],
    reasoning={"effort": "none"},
)
for item in response.output:
    if item.type == "function_call":
        print(item.name, item.parsed_arguments)
        print("day:", item.parsed_arguments.day)
```

```
python s02_pydantic_tool.py
```

```
get_hours day='Sunday'
day: Sunday
```

You send a tool made this way with `parse()` from [Chapter 14](ch14-structured-output.md), instead of `create()`. Then the model's request comes back with `parsed_arguments` attached. It's an object Pydantic has already checked, so you can use it right away, as in `item.parsed_arguments.day`, without `json.loads()`. This approach is handy when you have lots of tools or complicated arguments. In this appendix, we write the definitions as dictionaries by hand, so you can see exactly what goes back and forth with the model.

## E.3 Sending the Result Back {#sE-3}

Here's the part that takes the model's request and runs the function:

```{.python filename="s03_round_trip.py"}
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
```

`call_tool()` looks at the tool's name and uses `if` and `elif` from [Chapter 3](ch03-making-decisions.md) to pick the right function to call. If the model asks for a name it doesn't know, nothing runs, and that fact goes back as text.

This is important. Your code doesn't run a function merely because the model asked for it. Only the functions you've allowed ever run.

Now for the whole round trip:

```{.python filename="s03_round_trip.py"}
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
```

The list comprehension from [Section 4.5](ch04-lists-and-loops.md#s4-5) picks out the tool requests. The model doesn't always ask for a tool. Sometimes it answers directly, and then `calls` is empty, so `if not calls` returns that answer right away. That saves a second request.

Think back to the message list in [Chapter 5](ch05-dictionaries-and-data-structures.md). To keep a conversation going, you had to send everything so far, again. Tool calling works the same way. The second request has to include all three of these:

1. The user's question.
2. The model's request to call a tool. `items += response.output` adds everything the model sent back to the end of `items`. Both are lists, and `+=` joins the second list onto the first, so `items` now ends with the model's request.
3. The result of running the function. It's a dictionary with `"type": "function_call_output"`, the matching `call_id`, and the result text in `output`.

This shape matches the example in OpenAI's documentation. The model reads all three and thinks, in effect, "Ah, I asked for the Sunday hours, and here's what came back." Then it writes its answer.

```{.python filename="s03_round_trip.py"}
if __name__ == "__main__":
    print(ask_with_tools("Is the library open on Sunday?"))
    print(ask_with_tools("How late is the library open on Friday?"))
```

```
python s03_round_trip.py
```

```
  (tool get_hours{"day":"Sunday"} -> Sunday: closed. Closed on January 1.)
The library is closed on Sunday. It is also closed on January 1st.
  (tool get_hours{"day":"Friday"} -> Friday: 9:00-17:00. Closed on January 1.)
The library is open until 5:00 PM on Friday.
```

The lines in parentheses are the record of tool calls that our code printed. This time, the answers are right. The library is open until 17:00 on Friday and closed on Sunday.

The model didn't make anything up from memory. It answered from the data our functions handed it. Compare that with the "two weeks" in [Chapter 13](ch13-prompts-and-conversations.md).

## E.4 Handling Several Tools {#sE-4}

When there are several tools, the model picks the one that fits the question. If a question needs more than one tool, the model may ask for several at once, or look at one result and then ask for another tool. So you build it as a loop that keeps going until the model stops asking for tools.

Build that loop with the two library tools from [Section E.2](appendix-e-tool-calling.md#sE-2).

```{.python filename="s04_many_tools.py"}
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
```

What's new compared with [Section E.3](appendix-e-tool-calling.md#sE-3) is the loop:

- If the model's answer has no `function_call` in it, the model doesn't need any more tools, so the function returns the answer and ends.
- If there are calls, it runs them all, attaches the results, and asks again.
- `max_rounds` sets a limit on how many times the loop can go around. It's a fence that keeps the model from asking for tools forever. It's the same idea as `max_output_tokens` in [Chapter 12](ch12-openai-compatible-api-basics.md).
- `for _ in range(max_rounds):` uses `_` as the loop variable. The loop only needs to run a set number of times, and the round number itself is never used. A single underscore is how Python programmers say "I need a name here, but I won't use it."

`calls = [i for i in response.output if i.type == "function_call"]` is a list comprehension from [Chapter 4](ch04-lists-and-loops.md) that picks out only the tool calls. The `print()` line is also shorter than in [Section E.3](appendix-e-tool-calling.md#sE-3)—it omits `-> {result}` to keep multi-tool output tidy.

```{.python filename="s04_many_tools.py"}
if __name__ == "__main__":
    question = "When is the library open on Saturday, and what's on?"
    print(ask_with_tools(question))
```

```
python s04_many_tools.py
```

```
  (tool get_hours{"day":"Saturday"})
  (tool get_events{"day":"Saturday"})
The library is open Saturday from 9:00 AM to 5:00 PM, except for Jan. 1.
There is a Teen Code Club on Saturday at 2:00 PM.
```

For a single question, the model picked two tools and called both. It found the hours with `get_hours` and the events with `get_events`, and combined them into one answer.

### When the Model Gets the Arguments Wrong

Our `call_tool()` trusts the model a little too much. It assumes `arguments` is always valid JSON with a `"day"` key in it. The tool definition asks for exactly that, and the model this book uses got it right in every test we ran. But small models do break formats now and then, as you saw in [Chapter 14](ch14-structured-output.md).

Say the model sends `{"date": "Saturday"}` instead. Then `args["day"]` raises `KeyError: 'day'`, and the whole program stops. If the JSON itself is broken, `json.loads()` raises a `JSONDecodeError`. Either way, the person asking gets a traceback instead of an answer.

The fix is to not let the error stop everything. Instead, hand the problem back to the model as text:

```{.python filename="s04_bad_arguments.py"}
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
```

- The whole body is now inside `try`, so both `json.loads()` and `args["day"]` are covered.
- Each kind of error gets its own `except`, as in [Section 8.2](ch08-errors-and-modules.md#s8-2). `JSONDecodeError` belongs to the `json` module, so we write `json.JSONDecodeError`.
- `as error` gives the exception a name, as in [Chapter 8](ch08-errors-and-modules.md). For a `KeyError`, that's the missing key, so the message says which key was missing.
- A tool name we don't know still falls through to the last line, the same as before.

Try it with good arguments and two kinds of bad ones. We call `call_tool()` directly here, without the model, so we can choose exactly what it receives:

```{.python filename="s04_bad_arguments.py"}
if __name__ == "__main__":
    print(call_tool("get_hours", '{"day": "Saturday"}'))
    print(call_tool("get_hours", '{"date": "Saturday"}'))
    print(call_tool("get_hours", '{"day": "Saturday"'))
```

```
python s04_bad_arguments.py
```

```
Saturday: 9:00-17:00. Closed on January 1.
Bad arguments for get_hours: missing 'day'.
Bad arguments for get_hours: not valid JSON.
```

Why return text instead of stopping? In the loop, that text goes back to the model as a `function_call_output`, like any other result. The loop goes around again, so the model gets another chance and may ask again with `day`. Even if it doesn't, the program keeps running, and the person still gets an answer.

Notice that we catch only these two errors, by name. That's the advice from [Chapter 8](ch08-errors-and-modules.md): catch only the errors you know how to handle. A typo in our own code should still stop the program, so we can see it and fix it.

## E.5 AI Practice: A Helper Connected to a Free Weather API {#sE-5}

Next is a weather tool. The weather comes from a service called **Open-Meteo**. You can use it without a key, and it's free for non-commercial use, up to 10,000 requests a day. Its data is published under a license called CC BY 4.0, so you have to credit the source ("Weather data by Open-Meteo.com") when you use it. You can read the terms of use at open-meteo.com/en/terms.

```{.python filename="weather.py"}
"""Current weather from Open-Meteo (free for non-commercial use, no key).

Weather data by Open-Meteo.com (CC BY 4.0).
"""

import json

import requests

WEATHER_WORDS = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 71: "light snow",
    73: "snow", 80: "light rain showers", 81: "rain showers",
    82: "heavy rain showers", 95: "thunderstorm",
}


def find_place(city: str) -> dict | None:
    """Look up coordinates. Returns None if not found, or an error dict."""
    place = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=30,
    ).json()
    if place.get("error"):
        return place
    if not place.get("results"):
        return None
    return place["results"][0]


def get_weather(city: str) -> str:
    try:
        spot = find_place(city)
        if spot is None:
            return f"I couldn't find a place called {city}."
        if spot.get("error"):
            reason = spot.get("reason", "unknown error")
            return f"The geocoding service said: {reason}"

        data = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": spot["latitude"],
                "longitude": spot["longitude"],
                "current": "temperature_2m,precipitation,weather_code",
            },
            timeout=30,
        ).json()
    except requests.RequestException as error:
        return f"Couldn't reach the weather service ({type(error).__name__})."
    if data.get("error"):
        reason = data.get("reason", "unknown error")
        return f"The weather service said: {reason}"

    try:
        weather = data["current"]
        country = spot.get("country_code", "")
        place_label = (
            f"{spot['name']}, {country}" if country else spot["name"]
        )
        return json.dumps({
            "place": place_label,
            "temperature_c": weather["temperature_2m"],
            "precipitation_mm": weather["precipitation"],
            "sky": WEATHER_WORDS.get(weather["weather_code"], "unknown"),
            "source": "Weather data by Open-Meteo.com",
        })
    except KeyError:
        return "The weather service returned an unexpected format."


WEATHER_TOOL = {
    "type": "function",
    "name": "get_weather",
    "description": "Get the current weather in a city.",
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string", "description": "City name"}},
        "required": ["city"],
        "additionalProperties": False,
    },
}
```

Everything you learned in [Chapter 11](ch11-the-internet-and-apis.md) comes into play here:

- The weather API takes a latitude and longitude, not a city name. So the job is split in two. `find_place()` looks up the city's coordinates with a place search API, and `get_weather()` asks for the weather at those coordinates. That's two requests, one after the other.
- `"current"` lists the values we want: temperature, precipitation, and the weather code. The weather comes back as a numeric code, so part of the code table from the documentation is copied into a dictionary, `WEATHER_WORDS`, to turn the codes into words.
- The result is returned as JSON text, made with `json.dumps()` from [Chapter 7](ch07-strings-and-files.md). Models read tidy text like this well.
- Two short pieces of syntax show up here: `type(error).__name__` returns the error's class name as a string (such as `"ConnectionError"`), and `f"{spot['name']}, {country}" if country else spot["name"]` is the one-line choice from [Section 3.2](ch03-making-decisions.md#s3-2).

### Adding the Weather Tool to the Helper

Now let's add the weather tool to the helper from [Section E.4](appendix-e-tool-calling.md#sE-4). Three things change:

```{.python filename="s05_weather_helper.py"}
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
```

- The tool list: `ALL_TOOLS` is the list of library tools (`TOOLS`) with the weather tool added.
- The instructions: they now say to use a tool for the weather too, and to mention where the weather came from. That's because of Open-Meteo's terms of use.
- `call_tool()`: it's the safe version from [Section E.4](appendix-e-tool-calling.md#sE-4), with one more `elif` that calls `get_weather`.

`ask_with_tools()` is the same as in [Section E.4](appendix-e-tool-calling.md#sE-4), except that `tools=TOOLS` becomes `tools=ALL_TOOLS`. Adding a tool doesn't change the loop.

```{.python filename="s05_weather_helper.py"}
if __name__ == "__main__":
    question = (
        "I live in Seattle. What's on at the library this Saturday, "
        "and should I bring an umbrella right now?"
    )
    print(ask_with_tools(question))
```

```
python s05_weather_helper.py
```

```
  (tool get_events{"day":"Saturday"})
  (tool get_weather{"city":"Seattle"})
On Saturday, the library will have a Teen Code Club at 2:00 PM. The weather in Seattle is partly cloudy with no precipitation right now, according to Open-Meteo.com. So you probably don't need an umbrella.
```

The model found the events with the library tool and the weather with the weather tool, then combined them into one answer. It also followed the instruction to name the weather source (Open-Meteo.com).

### When a Tool Fails

While we were writing this appendix, the weather tool failed. The place search worked, but the weather API sent back a 429 status code with this JSON:

```
{"reason":"Daily API request limit exceeded. Please try again tomorrow.","error":true}
```

That means the daily limit had been used up. We'd made only a few requests, but it seems requests from other users sharing the same internet address were counted along with ours. The first version of the code wasn't ready for this, so the whole program stopped with a `KeyError`. Later, we also ran into a `ConnectionError`, when the connection dropped for a moment.

So the current `get_weather()` doesn't raise exceptions when something goes wrong. It returns text instead, the same idea as the safe `call_tool()` in [Section E.4](appendix-e-tool-calling.md#sE-4). Notice also that `weather.py` skips `raise_for_status()` so it can read Open-Meteo's JSON `"reason"` message on HTTP 429 instead of crashing first.

If the service sends back `"error"`, it returns the reason. If the connection itself fails, it catches `requests.RequestException` from [Chapter 11](ch11-the-internet-and-apis.md) and returns what went wrong. Here's what a run looks like when the weather service has hit its limit:

```
  (tool get_events{"day":"Saturday"})
  (tool get_weather{"city":"Seattle"})
Saturday, there is a Teen Code Club at 2:00 PM. I am unable to check the Seattle weather right now because of daily usage limits. Please try again later or look for a different time and place if it is raining.
```

The program didn't stop. It still gave the event information, and it honestly said it couldn't check the weather right now. Because tools reach out into the world, they can fail at any time. When a tool reports its failure as text, the AI can pass that on to the person.

## E.6 Using Tools Safely: Ask First {#sE-6}

The tools so far only read information. Calling one by mistake doesn't change anything. But tools that change things, like renewing a loan, canceling a hold, or sending an email, are a different matter. The model can be wrong. A user might say "tell me about Dune," and the model might ask to renew it.

So tools that change something get two safety measures:

1. **Your code enforces the rules.** Whether something can be renewed isn't left to the model. Your function checks.
2. **You ask the person before running it.**

```{.python filename="s06_confirm.py"}
"""A tool that changes something must ask the person first."""

import json

from settings import AI_MODEL, client

LOANS = {
    "dune": {"renewals_used": 1, "has_hold": False},
    "matilda": {"renewals_used": 2, "has_hold": False},
    "kindred": {"renewals_used": 0, "has_hold": True},
}

RENEW_TOOL = {
    "type": "function",
    "name": "renew_book",
    "description": "Renew one of the member's borrowed books.",
    "parameters": {
        "type": "object",
        "properties": {"title": {"type": "string"}},
        "required": ["title"],
        "additionalProperties": False,
    },
}


def renew_book(title: str) -> str:
    loan = LOANS.get(title.strip().lower())
    if loan is None:
        return f"{title} isn't on this member's account."
    if loan["has_hold"]:
        return f"Can't renew {title}: someone has placed a hold on it."
    if loan["renewals_used"] >= 2:
        return f"Can't renew {title}: it has already been renewed twice."

    answer = input(f"Renew '{title}' now? (y/n) ").strip().lower()
    if answer not in ("y", "yes"):
        return "The member decided not to renew."
    loan["renewals_used"] += 1
    return f"Renewed {title}. Renewals used: {loan['renewals_used']} of 2."
```

`renew_book()` puts Willow Creek Library's rules into code, exactly as they are. If there's a hold, it says no. If the item has already been renewed twice, it says no. It's the same renewal rule you wrote with `if` in [Chapter 3](ch03-making-decisions.md).

Right before it actually renews anything, it asks the member to confirm with `input()`. In a web service like Chapters 16 and 17, you wouldn't call `input()` on the server. Instead, the server sends the proposed action to the browser and runs it only after the user clicks a confirmation button.

```{.python filename="s06_confirm.py"}
def answer_renewal_request(question: str) -> str:
    instructions = "You help members renew books. Be brief."
    items = [{"role": "user", "content": question}]
    response = client.responses.create(
        model=AI_MODEL,
        instructions=instructions,
        input=items,
        tools=[RENEW_TOOL],
        reasoning={"effort": "none"},
    )
    items += response.output
    calls = [item for item in response.output
             if item.type == "function_call"]
    if not calls:
        return response.output_text

    for call in calls:
        if call.name != "renew_book":
            result = f"Unknown tool: {call.name}"
        else:
            try:
                title = json.loads(call.arguments)["title"]
                result = renew_book(title)
            except (json.JSONDecodeError, KeyError, TypeError, AttributeError):
                result = "Bad arguments for renew_book."
        items.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": result,
        })
    final = client.responses.create(
        model=AI_MODEL,
        instructions=instructions,
        input=items,
        reasoning={"effort": "none"},
    )
    return final.output_text


if __name__ == "__main__":
    questions = [
        "Please renew Dune.",
        "Renew Kindred for me.",
        "Can you renew Dune again?",
    ]
    for question in questions:
        print("Member:", question)
        print("AI:", answer_renewal_request(question), "\n")
```

`answer_renewal_request()` is the same round trip as `ask_with_tools()` in [Section E.3](appendix-e-tool-calling.md#sE-3). It sends the question and the tool, and if the model asks for `renew_book`, it runs it, attaches the result, and asks once more. Like [Section E.3](appendix-e-tool-calling.md#sE-3) (and unlike E.4's loop), the second call omits `tools=`, so the model replies in text. Three things are different from [Section E.3](appendix-e-tool-calling.md#sE-3):

- There's only one tool, `RENEW_TOOL`. The instructions are kept in an `instructions` variable and passed the same way in both requests.
- The arguments get the same protection as in [Section E.4](appendix-e-tool-calling.md#sE-4). If they aren't valid JSON, or `title` is missing, the `except` catches it and sends the model a short message instead of crashing. One `except` can list several kinds of errors in parentheses.
- Asking the person to confirm doesn't happen in this function. It happens inside `renew_book()`. That way, however the model phrases its request, nothing gets renewed without the confirmation step.

```
python s06_confirm.py
```

```
Member: Please renew Dune.
Renew 'Dune' now? (y/n) y
AI: I have renewed *Dune*. You've used all 2 available renewals for this book.

Member: Renew Kindred for me.
AI: I'm sorry, but I couldn't renew the book "Kindred" as it currently has a hold from another member. You'll need to wait until the next user who wants it is done.

Member: Can you renew Dune again?
AI: Sorry, I cannot renew *Dune*. It has already been renewed twice.
```

In all three cases, our code made the decision. Dune was renewed after the member confirmed. Kindred was turned down by the code because of the hold. And when the member tried to renew Dune again, the code turned it down because of the renewal limit. All the model did was put those results into words for a person.

Even those words aren't perfect. Look at the answer about Kindred. It says the member will "need to wait until the next user who wants it is done." But the one who has the book right now is this very member, and with a hold on it, waiting won't get it renewed. The member needs to return it.

Still, because the code made the decision, the book didn't get renewed by mistake. Don't leave decisions where the model can get them wrong. That's the heart of these safety measures.

Keep this principle in mind whenever you give an AI tools. The model gets permission only to ask. The power to decide stays with your code and with people.

Tools that only read can run right away. Tools that change things check the rules in code and ask a person first. In Exercise 3, you'll turn this distinction into code.

Put these pieces together: a list of tools, a loop that keeps going until the model has what it needs, and code that checks the rules before changing anything. That loop is the skeleton of an **AI agent**. Modern AI agents build on this exact loop—if you want to go further with it, see the companion agent-harness course in [Section 21.7](ch21-from-here-to-production.md#s21-7).

## Summary

- In tool calling, the model doesn't run functions itself. It asks for them to be run. Your code runs them and sends back the results, and then the model writes its answer.
- A tool is made of a Python function and a tool definition (a name, a description, and a JSON schema for the arguments). The model reads the descriptions to pick tools.
- The model's request arrives as a `function_call` in `output`, and its `arguments` are a JSON string. You send the result back as a `function_call_output` with the `call_id` attached, and you send both the request and the result back together.
- With several tools, loop until the model stops asking for them, and put a limit on how many times the loop runs.
- Tools can fail, and the model can send bad arguments. Instead of raising exceptions, return the reason as text.
- For tools that change something, check the rules in code and ask a person before running them.

## Exercises

1. **A book search tool.** ★★★ Turn the Open Library search from [Chapter 11](ch11-the-internet-and-apis.md) into a tool and give it to the helper. Check that for a question like "Find me books by Octavia Butler," the model calls the search tool and answers from the results. If the search fails, have it return the reason as text instead of raising an exception.

2. **A record of tool calls.** ★★☆ In the loop from [Section E.4](appendix-e-tool-calling.md#sE-4), record the name, arguments, and result of every tool that runs in a list, and show the whole record after printing the answer. Try it with a question that needs two tools, like "What time does the library open on Wednesday, and what events are on?"

3. **Separate reading tools from changing tools.** ★★☆ Put the names of the tools that only read in a set. Then write a `run_tool()` function that always asks for confirmation with `input()` before running any other tool. If the user says no, it doesn't run the tool and returns "The member said no."
