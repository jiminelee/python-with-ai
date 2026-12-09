# Chapter 16: Turning Your AI into an API

The terminal chatbot from [Chapter 13](ch13-prompts-and-conversations.md) works. But it works for exactly one person: whoever is sitting at your computer, typing into your terminal.

Now suppose the person who runs the library's website asks, "Could we put your help desk on our site?" Or a friend wants to use it from their own Python script. Right now, the only way in is to run your file. The screen (`input()` and `print()`) and the part that calls the AI are tangled together in one program.

In this chapter, you'll pull the AI part out into a program of its own: an API server. In [Chapter 11](ch11-the-internet-and-apis.md), you called Open Library's API. This time, you're on the other side. You'll build an API that other programs call.

The tool for this is **FastAPI**. It's pure Python, and a lot of what you've learned comes back here. You'll learn to read decorators, and the type hints from [Chapter 6](ch06-functions.md) come back. Pydantic from [Chapter 14](ch14-structured-output.md) checks the requests, and the `Chatbot` from [Chapter 13](ch13-prompts-and-conversations.md) answers them.

Here's what you'll learn:

- Why you'd run a separate server
- How to make your first endpoint
- How to define request and response models
- How to build a `/chat` endpoint
- How to test your server with the automatic docs (`/docs`) and with Python
- How to stream a response
- How to build a terminal chat that talks to your server
- How to attach a ready-made chat page and read it like a map

The examples for this chapter are in `companion/ch16/`. Set it up the way [Appendix F](appendix-f-chapter-setup.md) describes. In short, open the folder in VS Code, make and activate a virtual environment, and install `requirements.txt`. Then copy `.env.example` to `.env` and pick the `.venv` Python. As in [Chapter 10](ch10-from-notebook-to-project.md), the label above each code block is the file's name in that folder.

## 16.1 Why a Separate Server? {#s16-1}

In the programs you've built so far, the screen and the AI code were one and the same. The terminal chatbot talked to people with `input()` and `print()`, and the code that called the AI lived in the same file.

Let's split that in two:

- The **backend** is the part that calls the AI, remembers conversations, and enforces the rules. People never see it.
- The **frontend** is the screen people look at and click on. It could be a web page, or it could be some other program.

The two talk to each other over HTTP, the same way your code talked to Open Library in [Chapter 11](ch11-the-internet-and-apis.md). The frontend sends a question as a POST request, and the backend sends back the answer as JSON.

```mermaid
flowchart TB
    subgraph screens["Screens"]
        P["Python script<br/>(requests)"]
        D["/docs page"]
        W["Chat page<br/>(web/)"]
    end
    subgraph server["API server (FastAPI)"]
        E1["POST /chat"]
        E2["POST /chat/stream"]
        B["Chatbot<br/>one per session_id"]
        E1 <--> B
        E2 <--> B
    end
    P <-- "JSON in / JSON out" --> E1
    D <-- "JSON in / JSON out" --> E1
    P <-- "JSON in / pieces out" --> E2
    W <-- "JSON in / pieces out" --> E2
    B <-- "Responses API" --> O["Ollama"]
```
*Figure 16-1: The screen and the server, split apart. A Python script, the /docs page, and a chat page all send requests to the same API server and get answers back. The server calls Ollama to write the answers.*

Splitting them like this has some real benefits:

- *You can swap the screen.* In this chapter alone, you'll use the same server from a Python script, from the `/docs` page, from a terminal chat, and from a web page. The server code stays the same.
- *Secrets can stay on the server.* When you switch to OpenAI in [Chapter 20](ch20-deploying-to-the-cloud.md), you'll have an API key. The key lives only on the server and never goes to the people using it. [Section 17.5](ch17-final-project.md#s17-5) covers this in detail.
- *Lots of people can use it at once.* One server keeps track of many people's conversations, each one separately.

## 16.2 Your First Endpoint {#s16-2}

This chapter's `requirements.txt` includes `fastapi[standard]`. The `standard` in square brackets means "also install the tools people usually use with FastAPI." That includes the program that runs the server (Uvicorn) and the `fastapi` command. FastAPI's official documentation recommends installing it this way.

### Reading Decorators First

The code below has a line you haven't seen before. The line above the function that starts with `@` is called a **decorator**:

```python
@app.get("/hello")
def hello() -> dict:
    return {"message": "Hello from Willow Creek Library"}
```

It looks strange the first time, but to read it you only need two meanings. First, there's one thing you need to know about functions: in Python, they're objects too, as you saw in [Section 9.5](ch09-classes.md#s9-5). You can run the examples below from `companion/ch16/s02_decorators.py`.

#### Functions Are Values Too

```{.python filename="s02_decorators.py"}
def shout(text: str) -> str:
    return text.upper() + "!"


say = shout
print(say("quiet please"))
print(type(shout))
```

```
QUIET PLEASE!
<class 'function'>
```

`say = shout` doesn't **call** the function (there are no parentheses). It puts another name tag on the function itself. So calling `say(...)` runs `shout`. And `type(shout)` shows that a function is an object of the `function` class. Like a number or a string, a function is a value you can store in a variable and pass to another function.

```{.python filename="s02_decorators.py"}
def apply_to_titles(titles: list[str], change) -> list:
    return [change(title) for title in titles]


print(apply_to_titles(["dune", "matilda"], shout))
print(apply_to_titles(["dune", "matilda"], len))
```

```
['DUNE!', 'MATILDA!']
[4, 7]
```

`apply_to_titles()` takes a function as an argument and applies it to each title. You can pass it our own `shout` or Python's `len`.

#### @ Means "Add Behavior" or "Sign Up"

Decorators make use of this fact. When you write `@something` above a function, Python passes the function to `something` as soon as the function is defined. Then `something` either wraps extra behavior around the function, or signs the function up somewhere.

Try the "add behavior" kind with a decorator from the standard library.

```{.python filename="s02_decorators.py"}
import time
from functools import cache


@cache
def slow_lookup(title: str) -> str:
    time.sleep(2)  # pretend this asks a slow server
    return f"{title}: shelf 7"


start = time.time()
print(slow_lookup("Dune"))
print(f"{time.time() - start:.1f}s")

start = time.time()
print(slow_lookup("Dune"))
print(f"{time.time() - start:.1f}s")
```

```
Dune: shelf 7
2.0s
Dune: shelf 7
0.0s
```

`slow_lookup()` waits 2 seconds, pretending to ask a slow server. But with `@cache` on it, the second call with the same argument didn't wait at all. It answered right away. That's because `@cache` added a feature on top: remember a result once it's been worked out, and reuse it. Not one character inside the function changed.

The other kind is "sign up." That's the one you're about to use: `@app.get("/hello")` tells the web server `app`, "when someone visits the address `/hello`, run this function." The one calling the function isn't you. It's the web server.

When you come across a decorator, read it like this: "This adds behavior to the function, or signs the function up somewhere. To find out what, look up the name after `@` in the documentation."

#### [Optional] Writing Your Own Decorator

This part is optional. You can skip it and still follow everything in later chapters.

A decorator is "a function that takes a function and returns a new function with something added on." Let's write a decorator that times how long a function takes.

```{.python filename="s02_decorators.py"}
def timed(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        print(f"({func.__name__} took {time.time() - start:.1f}s)")
        return result

    return wrapper


@timed
def find_shelf(title: str) -> str:
    time.sleep(1)  # pretend this asks a slow server
    return f"{title}: shelf 7"


print(find_shelf("Matilda"))
```

```
(find_shelf took 1.0s)
Matilda: shelf 7
```

- `timed()` takes a function, `func`, and returns `wrapper()`, which it defines inside itself.
- `wrapper()` notes the start time, calls the original function, prints how long it took (`func.__name__` is the function's name as a string), and returns the result.
- `*args, **kwargs` are the same ones you only read about in [Chapter 6](ch06-functions.md). They're here to pass along whatever arguments the original function takes, unchanged.
- Putting `@timed` on a function does the same thing as `find_shelf = timed(find_shelf)`. From then on, calling `find_shelf` runs `wrapper`.

### The First Server

Now for your first server:

```{.python filename="s02_hello.py"}
"""Your first API server: two endpoints."""

from fastapi import FastAPI, HTTPException

app = FastAPI()

HOURS = {
    "monday": "9:00 to 20:00",
    "tuesday": "9:00 to 20:00",
    "wednesday": "9:00 to 20:00",
    "thursday": "9:00 to 20:00",
    "friday": "9:00 to 17:00",
    "saturday": "9:00 to 17:00",
    "sunday": "closed",
}
```

```{.python filename="s02_hello.py"}
@app.get("/hello")
def hello() -> dict:
    return {"message": "Hello from Willow Creek Library"}
```

```{.python filename="s02_hello.py"}
@app.get("/hours/{day}")
def hours(day: str) -> dict:
    day = day.lower()
    if day not in HOURS:
        raise HTTPException(status_code=404, detail=f"No such day: {day}")
    return {"day": day, "hours": HOURS[day]}
```

- `app = FastAPI()` is the web server app. Every feature you build from here on gets signed up with this `app`.
- `@app.get("/hello")` is the "sign up" kind of decorator you met in the previous part of this section. It tells `app`, "when someone sends a GET request to the address `/hello`, run the function below." The server calls the function, not you.
- An address bundled with the function that handles it is called an **endpoint**. The `/search.json` you called on Open Library in [Chapter 11](ch11-the-internet-and-apis.md) was an endpoint too.
- When the function returns a dictionary, FastAPI turns it into JSON and sends it. The return type `-> dict` is a type hint.
- The part in curly braces in `"/hours/{day}"` is a **path parameter**. Send a request to `/hours/Friday`, and `"Friday"` comes into the function as the argument `day`. The names have to match.
- If the day doesn't exist, the function raises an `HTTPException`. Raise an exception with `raise`, and FastAPI turns it into a response with a 404 status code ("not found") and the reason.

Now run the server. A server isn't a script that runs and ends. It starts and then waits for requests, so you start it with a command made for that, not with `python`.

```
fastapi dev s02_hello.py
```

```
 ⚡️ Starting FastAPI in development mode

 🐍 Using import string: s02_hello:app

 🌐 Server started at http://127.0.0.1:8000
    Documentation at http://127.0.0.1:8000/docs

  Logs:

 ▕  Will watch for changes in these directories:
    ['.../companion/ch16']
 ▕  Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
 ▕  Started reloader process [22527] using WatchFiles
 ▕  Started server process [22529]
 ▕  Waiting for application startup.
 ▕  Application startup complete.
```

`127.0.0.1` is a special address that always means "this very computer." You'll also see it written as `localhost`. The server is waiting at port 8000, a numbered door on your computer.

`dev` means development mode. When you change the code and save, the server restarts on its own ("Will watch for changes"). To stop it, press **Ctrl+C**.

Type `http://127.0.0.1:8000/hello` into your browser's address bar. A request that a browser sends from the address bar is a GET request.

```
{"message":"Hello from Willow Creek Library"}
```

Open `/hours/Friday` and `/hours/Funday` too.

```
{"day":"friday","hours":"9:00 to 17:00"}
```

```
{"detail":"No such day: funday"}
```

The second one came with a 404 status code. You've built your first web server. Your Python functions can now be called by address.

## 16.3 Defining Request and Response Models {#s16-3}

Now it's time to put the chatbot on the server. Before that, let's settle on the shape of the data that goes back and forth. The side sending questions and the side receiving them both have to keep the same promise.

In [Chapter 14](ch14-structured-output.md), you used Pydantic models to set the shape of the AI's answers. You set the shape of requests and responses the same way.

```{.python filename="models.py"}
"""What a request to /chat must look like, and what comes back."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=2000)


class ChatReply(BaseModel):
    session_id: str
    reply: str
    remembered: int
```

- `ChatRequest` is the request the frontend sends. It has to have a `session_id`, which says whose conversation this is, and a `message`, which is the question.
- `Field(min_length=1, max_length=2000)` blocks empty questions and questions that are too long. A very long question could go over the model's context limit, and it takes a long time to handle, too.
- `ChatReply` is the response the server sends back. It holds the AI's answer in `reply`, and the number of messages it remembers right now in `remembered`.

Why do we need a `session_id`? Many people use the server at once, and Sam's questions shouldn't get mixed up with Alex's. The server can't tell people apart on its own, so every request carries a name tag that says whose conversation it belongs to. That name tag is called a **session ID**.

## 16.4 The /chat Endpoint {#s16-4}

Next, put the `Chatbot` from [Chapter 13](ch13-prompts-and-conversations.md) on the server. The file `chatbot.py` in the same folder is a copy of it, so you don't need to type it again. `models.py` and `settings.py` sit there too.

```{.python filename="s04_chat.py"}
"""The Chatbot from Chapter 13, now behind an API."""

from fastapi import FastAPI, HTTPException
from openai import APIConnectionError, APITimeoutError

from chatbot import Chatbot
from models import ChatReply, ChatRequest
from settings import AI_MODEL, client

PERSONALITY = (
    "You are the friendly help desk at Willow Creek Library. "
    "Answer in at most two sentences, in plain text."
)

app = FastAPI(title="Willow Creek Library API")
bots: dict[str, Chatbot] = {}


def get_bot(session_id: str) -> Chatbot:
    if session_id not in bots:
        bots[session_id] = Chatbot(client, AI_MODEL, PERSONALITY)
    return bots[session_id]


@app.post("/chat")
def chat(request: ChatRequest) -> ChatReply:
    bot = get_bot(request.session_id)
    try:
        reply = bot.ask(request.message)
    except APITimeoutError:
        raise HTTPException(status_code=504, detail="The AI took too long.")
    except APIConnectionError:
        raise HTTPException(status_code=503, detail="The AI isn't answering.")
    return ChatReply(
        session_id=request.session_id,
        reply=reply,
        remembered=len(bot.messages),
    )


@app.post("/reset/{session_id}")
def reset(session_id: str) -> dict:
    if session_id in bots:
        bots[session_id].reset()
    return {"session_id": session_id, "remembered": 0}
```

- `bots` is a dictionary with session IDs as keys and `Chatbot` objects as values. Its type hint, `dict[str, Chatbot]`, says as much. Back in [Chapter 9](ch09-classes.md), you saw how separate `Chatbot` objects each keep their own memory. This dictionary keeps one per visitor.
- `get_bot()` makes a new chatbot if it hasn't seen the session ID before, and otherwise returns the chatbot that's already there.
- `@app.post("/chat")` is an endpoint that takes POST requests, because the question comes in the request's body, not in the URL.
- Look at the function's parameter, `request: ChatRequest`. When a type hint is a Pydantic model, FastAPI reads the JSON in the request body, checks it against `ChatRequest`, and then passes it in. If the check fails, FastAPI doesn't even call the function. It turns the request down with a 422 status code. So inside the function, you can trust that `request.message` isn't empty.
- The return type `-> ChatReply` matters too. FastAPI checks the response against this type and turns it into JSON. It also shows up in the documentation as the shape of the response.
- `bot.ask()` is wrapped in `try`. This part decides what to send back when something goes wrong with the AI server. You'll look at it closely below, in "When the AI Server Doesn't Answer."
- `/reset/{session_id}` wipes that person's conversation memory, so they can start over.

Stop the previous server with **Ctrl+C**, then run this command and leave it running. You'll try it out in the next section.

```
fastapi dev s04_chat.py
```

> **Restart the Server, and It Forgets the Conversations**
>
> The `bots` dictionary lives in the server program's memory. If you stop the server, or if `fastapi dev` notices a code change and restarts, every conversation is gone. Services that need to remember for a long time save conversations in a database. This book doesn't cover that, but a real service can't do without it. Also, this dictionary only ever grows as people show up. A real service needs to clear out sessions that haven't been used in a while, too.

> **When Many People Use It at Once** (you can skip this on a first read)
>
> FastAPI serves several requests at the same time (more on this in the box at the end of [Section 16.6](ch16-turning-your-ai-into-an-api.md#s16-6)). Requests from different people use different `Chatbot` objects, so that's fine. But if two requests with the same session ID arrive together, for example from a double-clicked send button, their messages can get mixed up in one `Chatbot`'s memory. A real service handles this with locks or a database. This book doesn't.
>
> Two smaller points. Session IDs should be hard to guess. Short names like `"sam"` keep the next two sections readable, but from [Section 16.7](ch16-turning-your-ai-into-an-api.md#s16-7) on, each session ID is a random one. And the Ollama on your computer handles only a few requests at a time, which is one reason a service with lots of users moves to a cloud AI, as in [Chapter 20](ch20-deploying-to-the-cloud.md).

### When the AI Server Doesn't Answer

In [Section 12.7](ch12-openai-compatible-api-basics.md#s12-7), you sorted the `openai` library's errors by kind. On a server, you can't leave those errors as they are. If an exception goes unhandled, FastAPI sends back only a 500 (something went wrong on the server), and the screen has no way of knowing what went wrong.

So `chat()` turns errors from the AI into fitting status codes and sends those back:

| `openai` exception | Status code sent back | Meaning |
|---|---|---|
| `APITimeoutError` | 504 Gateway Timeout | Another server our server was waiting on (the AI) took too long |
| `APIConnectionError` | 503 Service Unavailable | The service can't be used right now (the AI server is off) |

The `except`s come in the same order as in [Section 12.7](ch12-openai-compatible-api-basics.md#s12-7), for the same reason: `APITimeoutError` goes first. The reason goes in the `HTTPException`'s `detail`, as short English text.

You'll check this yourself in the next section, once you've met the `/docs` page.

> **Which Errors Should Users See?**
>
> Don't tell users too much about what went wrong. A full error message, for example, may include addresses or settings from inside your server. Give users a short note about what they can do, and look for the details in the server's terminal (the log).

## 16.5 Testing with /docs and with Python {#s16-5}

You've built a server, but nothing is calling it yet. There are two quick ways to try it: a page FastAPI makes for you, and a few lines of Python.

### The Automatic Docs (/docs)

FastAPI makes an API documentation page for you, automatically. With the server running, open `http://127.0.0.1:8000/docs` in your browser.

![Figure 16-2: The front of the /docs page. POST /chat and POST /reset/{session_id} are listed, and below them are schemas like ChatRequest and ChatReply.](assets/ch16/fig16-2-docs.png)\
*Figure 16-2: The front of the /docs page. POST /chat and POST /reset/{session_id} are listed, and below them are schemas like ChatRequest and ChatReply.*

The endpoints and Pydantic models you made are all laid out there. You didn't write a single line of documentation. FastAPI read your decorators, type hints, and Pydantic models and built it for you. This is what [Chapter 6](ch06-functions.md) meant when it said that tools read your type hints.

You can run the API right from this page, too:

1. Click **POST /chat** to expand it.
2. Click the **Try it out** button.
3. In the JSON in the **Request body** box, change `session_id` and `message`.
4. Click **Execute**.

![Figure 16-3: The result of running POST /chat from /docs. You can see the 200 status code and the reply and remembered fields in the response body.](assets/ch16/fig16-3-docs-chat.png)\
*Figure 16-3: The result of running POST /chat from /docs. You can see the 200 status code and the reply and remembered fields in the response body.*

Under **Server response**, the 200 status code and the response JSON appear. Above that, the **Curl** box even shows the command that sends the same request from a terminal.

This time, change `message` to the empty string `""` and run it.

![Figure 16-4: What happens when you send an empty message. You can see the 422 status code and "String should have at least 1 character."](assets/ch16/fig16-4-docs-422.png)\
*Figure 16-4: What happens when you send an empty message. You can see the 422 status code and "String should have at least 1 character."*

```
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

422 is the status code for "the request isn't in the shape we agreed on." `loc` says where the problem is (the `message` in the body), and `msg` says why. In [Chapter 14](ch14-structured-output.md), Pydantic filtered out the AI's bad answers. This time, it filtered out a person's bad request. Our function was never called, so the AI wasn't called either.

Now let's check what happens when the AI server is off. You can try this without turning Ollama off.

In `.env`, temporarily change the port in `AI_BASE_URL` from `11434` to `11999`, which nothing is using. Then restart the server (**Ctrl+C**, then `fastapi dev s04_chat.py` again—dev mode watches Python files, not `.env`). Run **POST /chat** again. Under **Server response**, you'll see a 503 status code and this body:

```
{"detail":"The AI isn't answering."}
```

After a few seconds, the 503 and the reason came back. The wait is the `openai` library trying the connection two more times on its own. Now the screen can look at the status code and tell the user the AI is taking a break. When you're done checking, put `.env` back the way it was and restart the server.

### Calling Your Server from Python

The `/docs` page is handy, but a program that uses your server will call it from code. In [Chapter 11](ch11-the-internet-and-apis.md), you sent requests to Open Library with `requests`. Your own server works the same way.

Leave the server running, and open a second terminal. In VS Code, click the **+** button in the terminal panel. Activate the virtual environment in the new terminal too, then run this:

```{.python filename="s05_client.py"}
"""Call our own API from Python, the way Chapter 11 called Open Library."""

import requests

URL = "http://127.0.0.1:8000/chat"

questions = ["Do you have e-books?", "How many can I borrow at once?"]
for question in questions:
    data = {"session_id": "sam", "message": question}
    response = requests.post(URL, json=data, timeout=300)
    response.raise_for_status()
    result = response.json()
    print("You:", question)
    print("Help desk:", result["reply"])
    print("Messages remembered:", result["remembered"])
```

```
python s05_client.py
```

```
You: Do you have e-books?
Help desk: Yes, we do! You can borrow them through our app or log in with your library card on our website.
Messages remembered: 2
You: How many can I borrow at once?
Help desk: You can borrow up to ten digital items at the same time. Each book or audiobook you check out counts as one of these ten spots!
Messages remembered: 4
```

Compare this with [Chapter 11](ch11-the-internet-and-apis.md). There, you sent a GET request and read `response.json()`. Here, `requests.post(URL, json=data)` sends a dictionary as JSON in a POST request (`timeout=300` gives a slower CPU-only machine plenty of time to answer). It's the shape `ChatRequest` asks for. `raise_for_status()` raises an exception if the server answered with an error, like a 422 or a 503.

The second question doesn't say what you're asking about, but the chatbot on the server remembered the earlier conversation and answered about e-books. `remembered` went from 2 to 4. "Ten digital items" is wrong, though.

At Willow Creek Library, you can borrow up to five e-books and audiobooks. This server doesn't have the guide. In [Chapter 17](ch17-final-project.md), you'll put the RAG engine from [Chapter 15](ch15-embeddings-and-rag.md) in this spot.

## 16.6 Streaming the Response {#s16-6}

`/chat` sends the answer all at once, after it's finished. With a small model, that takes anywhere from a few seconds to tens of seconds, and the screen sits frozen the whole time. Instead, send the answer a little at a time as it's written.

```{.python filename="s06_stream.py"}
"""Send the answer piece by piece with a StreamingResponse."""

from collections.abc import Iterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from chatbot import Chatbot
from models import ChatRequest
from settings import AI_MODEL, client

PERSONALITY = (
    "You are the friendly help desk at Willow Creek Library. "
    "Answer in at most two sentences, in plain text."
)

app = FastAPI(title="Willow Creek Library API")
bots: dict[str, Chatbot] = {}


def get_bot(session_id: str) -> Chatbot:
    if session_id not in bots:
        bots[session_id] = Chatbot(client, AI_MODEL, PERSONALITY)
    return bots[session_id]


@app.post("/chat/stream", response_class=StreamingResponse)
def chat_stream(request: ChatRequest) -> Iterator[str]:
    bot = get_bot(request.session_id)
    for piece in bot.stream(request.message):
        yield piece
```

Everything up through `get_bot()` is the same as in [Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4). What's different is the last endpoint:

- `response_class=StreamingResponse` means "don't send this endpoint's response all at once. Send it a little at a time, as the function produces it."
- The endpoint function has a `yield` in it. In other words, it's a generator. Every time the function yields, FastAPI sends that piece right away.
- The return type `Iterator[str]` is the same as for `Chatbot.stream()`. It means "produces pieces of text, one at a time."
- Inside the function, each piece `bot.stream()` produces is yielded right back out, unchanged. The generator you wrote in [Chapter 13](ch13-prompts-and-conversations.md) for the terminal now feeds a server.

Stop the previous server with **Ctrl+C**, then run:

```
fastapi dev s06_stream.py
```

Then receive the answer in another terminal:

```{.python filename="s06_stream_client.py"}
"""Print the streamed answer as it arrives."""

import requests

URL = "http://127.0.0.1:8000/chat/stream"

data = {"session_id": "sam", "message": "Are you open on Sunday?"}
with requests.post(URL, json=data, stream=True, timeout=300) as response:
    response.raise_for_status()
    response.encoding = "utf-8"
    for piece in response.iter_content(chunk_size=None, decode_unicode=True):
        print(piece, end="|", flush=True)
print()
```

```
python s06_stream_client.py
```

- `with ... as response:` makes sure the streaming connection closes cleanly when the loop finishes or fails, the same way `with open()` closes a file.
- `stream=True` means "don't wait for the whole response to arrive. Let me read it as it comes in."
- `response.iter_content(chunk_size=None, decode_unicode=True)` turns each piece that arrives into text, one at a time. Because `StreamingResponse` doesn't send a charset header by default, the line right above it sets `response.encoding = "utf-8"` so `requests` decodes the bytes as UTF-8. The requests documentation recommends doing it this way.
- A `|` is printed after each piece so you can see where one ends and the next begins.

```
Hello|!| We| are| closed| this| Sunday| as| we| have| no| staff| scheduled| that| day|.| If| you| need| urgent| access|,| please| check| our| website| for| emergency| hours| or| come| by| Monday| morning|.|
```

Pieces about the size of a word arrived as the model wrote them. Run it in a terminal, and you'll see the words appear one by one.

The words are flowing, but the facts are still made up. The Willow Creek Library is closed on Sundays because that's its schedule, not because "no staff" are scheduled, and it has no "emergency hours."

> **When Something Goes Wrong in the Middle of a Stream**
>
> In [Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4), `/chat` turned AI errors into a 503 or a 504. `/chat/stream` can't do that. Every response starts with its status code, and a streaming response sends 200 right away, before the first piece is written. If the AI fails after that, for example because Ollama is off, the server can only stop sending. The client gets a response that breaks off early, and the details show up in the server's terminal.
>
> So whatever reads a stream has to be ready for it to break. The terminal chat in [Section 16.7](ch16-turning-your-ai-into-an-api.md#s16-7) and the page in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8) both wrap their reading in `try` for this reason. And because `Chatbot.stream()` forgets a question that got no answer ([Section 13.6](ch13-prompts-and-conversations.md#s13-6)), the conversation is still clean when the user tries again.

> **You'll See `async def` Too, but `def` Is Enough for This Book**
>
> FastAPI's documentation and examples on the internet have lots of endpoints that start with `async def`. `async` is syntax for asynchronous programming, where a program does other work while it waits. Used well, it lets a server handle more requests at once, but there's a lot to learn, such as marking every wait inside the function with `await`.
>
> This book uses only `def`. FastAPI runs endpoints made with `def` on separate workers (threads), so it can take other people's requests even while it waits for the AI's answer. FastAPI's documentation says so too: if you're not sure, use a normal `def`. At the size of our service, `def` is plenty. When you see `async def` in other examples, read it as "the same kind of endpoint, written asynchronously."

## 16.7 AI Practice: A Terminal Chat That Talks to Your Server {#s16-7}

In [Chapter 13](ch13-prompts-and-conversations.md), you built a terminal chatbot that called the AI directly. You'll build it again, but this time the terminal program doesn't know anything about AI. It only talks to your server. If the server won't start because the port is in use, or you get a 404, 405, or 422, see [Appendix B](appendix-b-error-dictionary.md), [Section B.5](appendix-b-error-dictionary.md#sB-5).

First, one server with everything in it. `companion/ch16/server.py` already puts `/chat` from [Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4), `/chat/stream` from [Section 16.6](ch16-turning-your-ai-into-an-api.md#s16-6), and `/reset` together in one file. Its last lines are for [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8), so you can skip them for now. Stop the previous server with **Ctrl+C**, then run:

```
fastapi dev server.py
```

Then the client, in the second terminal:

```{.python filename="s07_chat_client.py"}
"""A terminal chat that talks to our own server, not to the AI."""

import uuid

import requests

SERVER = "http://127.0.0.1:8000"


def ask(session_id: str, question: str) -> None:
    data = {"session_id": session_id, "message": question}
    with requests.post(
        SERVER + "/chat/stream", json=data, stream=True, timeout=300
    ) as response:
        response.raise_for_status()
        response.encoding = "utf-8"
        for piece in response.iter_content(
            chunk_size=None, decode_unicode=True
        ):
            print(piece, end="", flush=True)
    print()


def main() -> None:
    session_id = str(uuid.uuid4())
    print("Ask the help desk. Type 'reset' to start over, Enter to quit.")
    while True:
        question = input("You: ").strip()
        if not question:
            break
        if question == "reset":
            try:
                res = requests.post(
                    SERVER + "/reset/" + session_id, timeout=10
                )
                res.raise_for_status()
                print("(Starting over.)")
            except requests.RequestException as error:
                print(f"(Something went wrong: {error})")
            continue
        print("Help desk: ", end="", flush=True)
        try:
            ask(session_id, question)
        except requests.RequestException as error:
            print(f"\n(Something went wrong: {error})")


if __name__ == "__main__":
    main()
```

```
python s07_chat_client.py
```

- `ask()` is `s06_stream_client.py` turned into a function. It sends one question to `/chat/stream` and prints the pieces as they arrive. This time, there's no `|` between them.
- `uuid.uuid4()` from the standard library makes a random ID, like `0f8b0e1c-6d2a-4a54-9e57-3c1c8a2f7b41`. Nobody can guess it, so nobody can barge into this conversation. `str()` turns it into text for the JSON.
- The loop is the same shape as the terminal chatbot in [Chapter 13](ch13-prompts-and-conversations.md): ask, answer, repeat, and quit on an empty line. Typing `reset` sends a POST to `/reset/` with this session's ID.
- `requests.RequestException` from [Chapter 11](ch11-the-internet-and-apis.md) catches every kind of `requests` error, from "the server isn't running" to a stream that breaks off. The chat says what went wrong and keeps going.

```
Ask the help desk. Type 'reset' to start over, Enter to quit.
You: Are you open on Sunday?
Help desk: Hello there! We are closed on Sundays to give our books a much-needed rest, but we'll be reopening as usual tomorrow from 10am to 6pm.
You: What about Saturday?
Help desk: Yes, we are fully open this Saturday from 9am to 8pm! Come on in and find that book you've been looking for.
You: reset
(Starting over.)
You: What did I just ask you?
Help desk: It sounds like you want to know what question I've answered so far! If you tell me again, I'll try my best to figure it out.
You:
```

"What about Saturday?" only makes sense if you remember the question before it, and the server did. After `reset`, the help desk had no idea what you'd asked, so starting over worked too. The hours are wrong again, though. Willow Creek is open 9:00 to 17:00 on Saturdays and opens at 9:00 on Mondays.

Look at what's missing from this file: there's no `import openai`, no `.env`, and no model name. All of that lives on the server now. That's the point of this chapter. Once you deploy your server in [Chapter 20](ch20-deploying-to-the-cloud.md), you can hand `s07_chat_client.py` to a friend with your public address. They can talk to your AI without setting it up.

## 16.8 Attaching a Ready-Made Chat Page {#s16-8}

A terminal chat is fine for you, but most people expect a page in their browser. Web pages are written in three other languages: **HTML** for what's on the page, **CSS** for how it looks, and **JavaScript** for what happens when you click. This is a Python book, so you won't learn those languages here. The companion folder comes with a chat page that's ready to use, in `web/`. You'll attach it to your server, and then learn to read it like a map, so you can find your way around and make small changes.

### Serving the Page from Your Server

Here are the last lines of `server.py`, the ones you skipped in [Section 16.7](ch16-turning-your-ai-into-an-api.md#s16-7):

```{.python filename="server.py"}
# Send index.html, style.css, and chat.js from the web folder.
# The API paths above are checked first.
app.frontend("/", directory="web")
```

`app.frontend("/", directory="web")` tells FastAPI, "for any address that isn't one of my endpoints, send the matching file from the `web` folder." The address `/` gets `index.html`, the page itself, which then asks for `style.css` and `chat.js` from the same folder.

The endpoints above it, like `/chat/stream`, still go to your functions, because FastAPI checks them first. Keep this line at the very bottom of the file, after all your `@app.get` and `@app.post` endpoints. (This shortcut requires the FastAPI version in `requirements.txt`; older examples online use `StaticFiles` with `app.mount()`.)

With the server from [Section 16.7](ch16-turning-your-ai-into-an-api.md#s16-7) still running (`fastapi dev server.py`), open `http://127.0.0.1:8000` in your browser and ask a couple of questions.

![Figure 16-5: The ready-made chat page served by server.py. The questions appear on the right, and the help desk's answers appear on the left, word by word.](assets/ch16/fig16-5-chat-page.png)\
*Figure 16-5: The ready-made chat page served by server.py. The questions appear on the right, and the help desk's answers appear on the left, word by word.*

The answer flows in word by word, the same way it did in your terminal. This time, the help desk even says the library is open on Sunday afternoons. A nicer screen doesn't make the answers any truer. [Chapter 17](ch17-final-project.md) gives the server the library's guide. And because the page and the API come from the same server, they get along without any extra settings (see the box on CORS at the end of this section).

### Reading the Page Like a Map

The `web/` folder has three files. Here's what each one holds, and what you're most likely to change:

| File | What it holds | What you might change |
|---|---|---|
| `index.html` | What's on the page: the title in the browser tab, the heading, the text box, and the buttons | Words, like the heading `Library Help Desk` or the hint in the text box `Ask about the library` |
| `style.css` | How the page looks: fonts, spacing, and colors | The colors, written like `#f4f1ea`. The comment at the top says which is which |
| `chat.js` | What happens when you click **Send** or **Start over** | Usually nothing. Read it to see which address the page calls |

Try a change. Open `web/index.html` in VS Code, find `<h1>Library Help Desk</h1>`, and change the words between `<h1>` and `</h1>` to `Willow Creek Help Desk`. Save, and reload the page in your browser. The heading changes.

You don't need to restart the server, because the server reads the file again every time the page asks for it. Change only the words between the tags, and leave the tags themselves (the parts inside `<` and `>`) alone.

Now let's find where the page talks to your server. Here's the heart of `chat.js`, with the setup lines left out (`// ...`, where the page creates the assistant speech `bubble` and opens a text stream `reader` on `response.body`):

```{.javascript filename="web/chat.js"}
async function sendQuestion(event) {
  // ...
  sendButton.disabled = true;  // one question at a time
  // ...
    const response = await fetch("/chat/stream", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: sessionId, message: question }),
    });
    // ...
    while (true) {
      const result = await reader.read();
      if (result.done) {
        break;
      }
      bubble.textContent += result.value;
    }
  // ...
}
```

You don't need to know JavaScript to see what this does, because you wrote the same thing in Python in [Section 16.7](ch16-turning-your-ai-into-an-api.md#s16-7). Here's the map:

| In `chat.js` | In `s07_chat_client.py` |
|---|---|
| `fetch("/chat/stream", { method: "POST", ... })` | `requests.post(SERVER + "/chat/stream", ...)` |
| `JSON.stringify({ session_id: sessionId, message: question })` | `json=data`, with `data = {"session_id": ..., "message": ...}` |
| `while (true) { ... reader.read() ... }` | `for piece in response.iter_content(...)` |
| `bubble.textContent += result.value` | `print(piece, end="", flush=True)` |

A few more things worth knowing as you read:

- `await` marks the places where the page waits, for the server's answer or for the next piece. JavaScript in the browser needs this mark wherever it waits. In Python, `requests` waits on that line without any mark.
- `sessionId` is made at the top of `chat.js` with `crypto.randomUUID()`, the browser's version of `uuid.uuid4()`. Each time you open the page, you get a new conversation.
- `sendButton.disabled = true` turns off **Send** while an answer is coming, which is what the box in [Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4) asked for.
- The page puts answers on the screen with `textContent`, which always shows text as plain text. Even if an answer contained something that looked like code for a web page, the browser would show it as letters instead of running it. [Section 17.5](ch17-final-project.md#s17-5) comes back to why that matters.
- **Start over** sends a POST to `/reset/` plus the session ID, the same as typing `reset` in the terminal chat.

### When the Page Doesn't Work

When something goes wrong in a Python program, you get a traceback in the terminal. A page in the browser keeps its errors in a different place: the **Console** in the browser's developer tools. In Chrome or Edge, press **Ctrl+Shift+J** on Windows, or **Command+Option+J** on a Mac.

Here's where to look, in order:

1. **The server's terminal.** Every request shows up as a line like `"POST /chat/stream HTTP/1.1" 200`. If there's no line, the page never reached your server. Check that the server is running and that the address in the browser is `http://127.0.0.1:8000`.
2. **The page.** If the server answered with an error, the bubble says `Something went wrong:` and the status code, like 422 or 500. If the server isn't running at all—or if Ollama isn't running when a stream starts or stops mid-stream—it says `Can't reach the server. Is it running?` (That's why checking the server's terminal first is always the quickest move.)
3. **The Console.** A red line here usually means a typo in `chat.js` or `index.html`. If you changed one of them, undo your last change (**Ctrl+Z**, or **Command+Z** on a Mac), save, and reload.

> **CORS: When the Page and the Server Are at Different Addresses**
>
> Our page and API come from the same server, so the browser lets the page read the answers. If you ever open a page from one address (say, a separate web server at port 5500) and have it call an API at another, the browser blocks the answers unless the API says that address is allowed. This rule is called **CORS** (cross-origin resource sharing). It protects people from websites that would quietly read answers from other sites, like their bank. FastAPI's documentation has a page called "CORS (Cross-Origin Resource Sharing)" that shows how to allow an address with `CORSMiddleware`. List only the addresses you need, and be careful with examples that allow everything with `["*"]`.

## Summary

- Splitting the screen (the frontend) from the AI code (the backend) lets you swap the screen, keep secrets on the server, and serve many people at once.
- Install with `pip install "fastapi[standard]"` and run with `fastapi dev file_name.py`. The server waits at `http://127.0.0.1:8000`.
- `@app.get()` and `@app.post()` are the "sign up" kind of decorator from [Section 16.2](ch16-turning-your-ai-into-an-api.md#s16-2). An address bundled with its function is called an endpoint. Return a dictionary, and it becomes JSON.
- A path parameter like `{day}` takes part of the address as an argument, and `HTTPException` sends an error response like a 404.
- Pydantic models set the shape of requests and responses. FastAPI turns down requests in the wrong shape with a 422, so they never reach your function.
- Many people's conversations are kept separately, in a dictionary keyed by session ID. Use random IDs that nobody can guess. The conversations are gone when the server restarts.
- On `/docs`, you can read the API and try it out yourself. From Python, call it with `requests.post(..., json=...)`, the way [Chapter 11](ch11-the-internet-and-apis.md) called other people's APIs.
- Use `response_class=StreamingResponse` and `yield` in the endpoint function, and the answer goes out piece by piece. Read it with `stream=True` and `iter_content()`.
- A program that uses your server needs no AI code and no settings. Everything about the AI stays on the server.
- `app.frontend()` sends a ready-made page from a folder. You can read the page like a map: words in `index.html`, colors in `style.css`, and which endpoint it calls in `chat.js`. Its errors show up in the browser's Console.

## Exercises

1. **An events endpoint.** ★★☆ Make `GET /events/{day}`. It takes a day of the week and returns a list of that day's events. For a day with no events, return an empty list, and for a name that isn't a day, return a 404. The events are Story Time (Wednesdays at 10:30, ages 2 to 5), Book Club (the first Thursday of each month at 18:30), and Teen Code Club (Saturdays at 14:00).

2. **See the conversation history.** ★★☆ Add `GET /history/{session_id}` to the server from [Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4). It returns the list of messages that the session's chatbot remembers. Define a `History` response model with Pydantic (use `messages: list[dict]`), and return a 404 for a session ID it doesn't know.

3. **Limit the length of questions.** ★☆☆ Lower the limit on `message` in `ChatRequest` to 500 characters. Then send a 600-character question with `requests`, and print the status code and the `msg` in `detail`.
