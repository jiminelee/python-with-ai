# Chapter 11: The Internet and APIs

Since [Chapter 1](ch01-running-ai-on-your-computer.md), you've been calling `client.responses.create()` and getting answers back from the AI. But what actually happens in between? At the end of [Chapter 1](ch01-running-ai-on-your-computer.md), we said in passing that Ollama is a server. Your code sends it requests that follow the rules of an API. Then we moved on.

Let's unpack that quick explanation. You'll learn how programs trade data over the internet, and you'll search for book information with a public API that needs no key. At the end, you'll send a question to Ollama by hand, without the `openai` library. You'll see what the library has been doing for you all along. That also shows you what you'll need to do yourself when you build your own server in Part 4.

Here's what you'll learn:

- What clients and servers, requests and responses are
- How URLs, GET and POST, and status codes work
- How JSON travels over the internet
- How to call a public API with `requests`
- What headers are, and how authentication works
- How to call the AI over plain HTTP, without an SDK

The examples for this chapter are in the `companion/ch11/` folder. Open the folder in VS Code, and set up the virtual environment and `.env` in the terminal. In Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

On macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Pick the `.venv` Python with **Python: Select Interpreter** in the Command Palette, and you're ready. [Section 10.3](ch10-from-notebook-to-project.md#s10-3) (virtual environments) and [Section 10.4](ch10-from-notebook-to-project.md#s10-4) (`.env`) explain what each command does. From [Chapter 12](ch12-openai-compatible-api-basics.md) on, [Appendix F](appendix-f-chapter-setup.md) lists these steps so you don't have to look them up.

## 11.1 Clients and Servers, Requests and Responses {#s11-1}

Most of what happens on the internet has the same shape. One program sends another program a **request**, and the other program sends back a **response**. The one making the request is called the **client**, and the one that waits for requests and responds to them is called the **server**. When you open a website in your browser, the browser is the client, and the computer that sends you the site is the server.

The rules that requests and responses follow are called **HTTP**. Almost all communication on the web happens over HTTP.

In [Chapter 1](ch01-running-ai-on-your-computer.md), we described an **API** as "a set of rules one program uses to ask another program for something." APIs come in many forms. The functions in a module you `import`, like the ones in [Section 8.3](ch08-errors-and-modules.md#s8-3), are also called an API, in the sense that they're the rules for using that module. An API where you ask a program across the internet to do something over HTTP is called a **web API**. Every API in this chapter is a web API.

From here on, when this book says "API" for short, it almost always means a web API.

```mermaid
sequenceDiagram
    participant C as Your program (client)
    participant S as Server
    C->>S: Request: GET https://openlibrary.org/search.json?q=dune
    S-->>C: Response: 200 OK + JSON
    C->>S: Request: POST http://localhost:11434/v1/responses + JSON
    S-->>C: Response: 200 OK + JSON
```
*Figure 11-1: Requests and responses. They have the same shape whether the server is far away or on your own computer.*

Servers don't live only in faraway data centers. As we said in [Chapter 1](ch01-running-ai-on-your-computer.md), Ollama is a server too, right inside your computer. Let's knock on its door ourselves. From this chapter on, we'll use `requests`, a library for sending HTTP requests. (If you're using OpenAI through [Appendix A](appendix-a-openai.md).7 instead of local Ollama, skip `s01_ollama_is_a_server.py`, `s05_headers.py`, and `s06_bad_request.py`. Those three talk to `localhost:11434` directly, so read their output here.)

```{.python filename="s01_ollama_is_a_server.py"}
"""Ollama is a server on your own computer. Let's knock on its door."""

import requests

response = requests.get("http://localhost:11434/", timeout=10)
print(response.status_code)
print(response.text)
```

```
python s01_ollama_is_a_server.py
```

```
200
Ollama is running
```

We sent a request to Ollama's address with `requests.get()`, and Ollama answered, "Ollama is running." The `response` that `requests.get()` returned holds the server's response. `response.text` is the text of the response's body, and `response.status_code` is the 200 printed at the top. We'll get to what 200 means in a moment. If you type this address into your browser's address bar, you'll see the same text, because a browser is an HTTP client too.

## 11.2 URLs, GET and POST, and Status Codes {#s11-2}

### Reading a URL

You write where a request goes as a **URL**. Let's take apart the search URL of Open Library, a free book information service.

```
https://openlibrary.org/search.json?q=dune&limit=3
```

```mermaid
flowchart LR
    a["https://<br/><br/>scheme<br/>(how to talk)"] --- b["openlibrary.org<br/><br/>host<br/>(which computer)"] --- c["/search.json<br/><br/>path<br/>(which thing)"] --- d["?q=dune&limit=3<br/><br/>query string<br/>(extra details)"]
```
*Figure 11-2: The parts of a URL: scheme, host, path, and query string.*

- `https://` says which set of rules to use. `https` is encrypted HTTP.
- `openlibrary.org` says which computer. It's called the **host**. In Ollama's `localhost:11434`, `localhost` is the host, and `11434` is the **port**, which says which door on that computer to go through.
- `/search.json` says which thing on that computer. It's called the **path**.
- Everything after the `?` is extra information. It's called the **query string**, and it's written as `name=value` pairs joined with `&`. Here, it means "search for dune (`q=dune`), and give me only 3 (`limit=3`)."

### GET and POST

Requests come in different kinds. Here are the two most common:

- **GET** means "give me something." Fetching search results and opening a page are GET requests. Any details you need go in the URL.
- **POST** means "take this and do something with it." Sending a sign-up form or a question to the AI are POST requests. The data you send goes in the request's **body**, not in the URL.

Every question you've sent the AI since [Chapter 1](ch01-running-ai-on-your-computer.md) has been a POST request. The question, the model name, and the message list all went in the body. You'll see this for yourself in [Section 11.6](ch11-the-internet-and-apis.md#s11-6).

### Status Codes

When a server responds, it starts by telling you how things went with a three-digit number. This is called a **status code**. The 200 you saw earlier is one.

```{.python filename="s02_status_codes.py"}
"""Every response comes with a status code."""

import requests

urls = [
    "https://openlibrary.org/search.json?q=dune&limit=1",
    "https://openlibrary.org/no-such-page.json",
]

for url in urls:
    response = requests.get(url, timeout=30)
    print(response.status_code, response.reason, url)
```

```
python s02_status_codes.py
```

```
200 OK https://openlibrary.org/search.json?q=dune&limit=1
404 Not Found https://openlibrary.org/no-such-page.json
```

- `response.reason` is the status code written as a human-readable phrase. 200 is OK, and 404 is Not Found.
- `timeout=30` means "if there's no answer in 30 seconds, stop waiting." It's the same idea as the `timeout` you gave the AI client in [Section 8.5](ch08-errors-and-modules.md#s8-5). A server across the internet might not answer at any moment, so every request in this chapter has a time limit.

Here are the status codes you'll run into most. The first digit alone tells you the general meaning.

| Code | Meaning | Whose fault? |
|---|---|---|
| 200 OK | It worked | — |
| 400 Bad Request | Something's wrong with the request | The client (us) |
| 401 Unauthorized | The server can't tell who you are (the key is missing or wrong) | The client |
| 404 Not Found | There's no such thing | The client |
| 429 Too Many Requests | You sent requests too often | The client |
| 500 Internal Server Error | Something went wrong on the server | The server |

Codes starting with 2 mean success, codes starting with 4 mean there's a problem with our request, and codes starting with 5 mean there's a problem with the server. The `NotFoundError` you saw in [Chapter 8](ch08-errors-and-modules.md) was really a 404 sent by the server, which the `openai` library turned into an exception.

## 11.3 JSON, Again {#s11-3}

In Chapters 5 and 7, you learned that JSON is shaped like dictionaries and lists nested inside each other. Most APIs on the internet send their responses as JSON.

```{.python filename="s03_json.py"}
"""Look at the raw JSON before picking values out of it."""

import json

import requests

response = requests.get(
    "https://openlibrary.org/search.json",
    params={"q": "dune", "fields": "title,first_publish_year", "limit": 2},
    timeout=30,
)
response.raise_for_status()
print(response.url)
print(response.headers.get("Content-Type"))

data = response.json()
print(type(data))
print(json.dumps(data["docs"], indent=2))
print("First result:", data["docs"][0]["title"])
```

```
python s03_json.py
```

```
https://openlibrary.org/search.json?q=dune&fields=title%2Cfirst_publish_year&limit=2
application/json
<class 'dict'>
[
  {
    "first_publish_year": 1965,
    "title": "Dune"
  },
  {
    "first_publish_year": 1969,
    "title": "Dune Messiah"
  }
]
First result: Dune
```

Let's go through it piece by piece:

- Instead of writing the query string into the URL ourselves, we passed it to `params=` as a dictionary. `requests` builds the URL for us. The `%2C` in the first line is a comma, rewritten in a form that's allowed in a URL. `requests` takes care of conversions like this for you, so always pass queries with `params=`.
- `response.raise_for_status()` checks that the request succeeded and stops with an error if it didn't ([Section 11.4](ch11-the-internet-and-apis.md#s11-4) covers how it works).
- `response.headers.get("Content-Type")` is `application/json`. That's the server telling us "the body is JSON." [Section 11.5](ch11-the-internet-and-apis.md#s11-5) covers headers.
- `response.json()` turns the JSON in the body into a dictionary. It does the same job as `json.loads()` in [Chapter 7](ch07-strings-and-files.md).
- When you meet an API for the first time, print its shape first with `json.dumps(..., indent=2)`, like this. Once you've seen which keys hold what, you can dig values out the way you did with nested structures in [Chapter 5](ch05-dictionaries-and-data-structures.md), as in `data["docs"][0]["title"]`.

## 11.4 Calling a Public API with requests {#s11-4}

Now let's write a function that searches for books. Open Library is a public API you can use for free, with no key. It does have usage guidelines, though. Use it at the pace of a person looking things up, don't fire off huge numbers of requests at once, and say what app you are. You can read the guidelines at [openlibrary.org/developers/api](https://openlibrary.org/developers/api).

```{.python filename="s04_search_books.py"}
"""Search Open Library's free, keyless API for books."""

import requests

SEARCH_URL = "https://openlibrary.org/search.json"
HEADERS = {"User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)"}


def search_books(query: str, limit: int = 3) -> list[dict]:
    params = {
        "q": query,
        "fields": "title,author_name,first_publish_year",
        "limit": limit,
    }
    response = requests.get(
        SEARCH_URL, params=params, headers=HEADERS, timeout=30
    )
    response.raise_for_status()
    return response.json()["docs"]
```

- `HEADERS` holds the app's name and a contact address. Open Library's guidelines ask programs to give their name and contact details, so it can tell who's sending requests. Change `you@example.com` to your own email address. [Section 11.5](ch11-the-internet-and-apis.md#s11-5) takes a closer look at headers, which carry this information.
- `fields` asks for only the information we need. That means less to download, so it's faster, and it's easier on the server.
- `timeout=30` is the time limit from [Section 11.2](ch11-the-internet-and-apis.md#s11-2). Always put a time limit on internet requests. Otherwise, if the server never answers, your program waits forever.
- `response.raise_for_status()` raises an exception if the status code starts with 4 or 5. It keeps you from treating a failed response as if it had worked.

Here's the `main()` that uses this function:

```{.python filename="s04_search_books.py"}
def main() -> None:
    query = input("Search for a book: ").strip()
    for book in search_books(query):
        authors = ", ".join(book.get("author_name", ["unknown author"]))
        year = book.get("first_publish_year", "year unknown")
        print(f"- {book['title']} by {authors} ({year})")


if __name__ == "__main__":
    main()
```

```
python s04_search_books.py
```

```
Search for a book: matilda
- Matilda by Roald Dahl (1988)
- Matilda's Wedding by Betty Neels (2000)
- Song of the brook by Matilda Nordtvedt (1990)
```

Your results may differ as Open Library's data changes. Notice the `get()` in `book.get("author_name", ["unknown author"])`, too. In real data, some books have no author information. When you work with external data, always assume something might be missing.

### Reading the API Docs

How did we know to use `q`, `fields`, and `limit` in `search_books()`? They're in the **API documentation** that Open Library publishes. Whenever you use an API for the first time, you start by reading its documentation. The documentation for the search API is at [openlibrary.org/dev/docs/api/search](https://openlibrary.org/dev/docs/api/search).

API documentation usually covers the same things:

- *The address*: the URL to send requests to. For search, it's `https://openlibrary.org/search.json`.
- *Parameters*: the names you can put in the query string, and what they mean. The table in the search documentation lists `q` (the search terms), `fields` (the information to send back), `sort` (how to order the results), and `lang` (the language). There are also `page` and `limit`, for getting results in batches.
- *Examples*: URLs you can actually send. The documentation has examples like `https://openlibrary.org/search.json?author=tolkien&sort=new`, which searches by author and puts the newest first.
- *Terms of use*: how often you're allowed to call it, and what you need to tell it (like the guidelines at the start of this section).

Following that example, let's search by author and get the newest books first. We'll import `HEADERS` and `SEARCH_URL` from `s04_search_books.py` instead of writing them again. Importing it won't ask you to type a book title, because `s04_search_books.py` keeps its `input()` call inside `if __name__ == "__main__":`.

```{.python filename="s04_search_by_author.py"}
"""Read the API docs, then use what they offer: author search, newest first."""

import requests

from s04_search_books import HEADERS, SEARCH_URL

params = {
    "author": "Octavia Butler",
    "sort": "new",
    "fields": "title,first_publish_year",
    "limit": 3,
}
response = requests.get(
    SEARCH_URL, params=params, headers=HEADERS, timeout=30
)
response.raise_for_status()

for book in response.json()["docs"]:
    year = book.get("first_publish_year", "year unknown")
    print(f"{year}  {book['title']}")
```

```
python s04_search_by_author.py
```

```
2025  Octavia E. Butler : Lilith's Brood : the Xenogenesis Trilogy
2024  Few Rules for Predicting the Future
2019  Parable of the Sower & Parable of the Talents
```

Instead of `q`, we used `author`, which was in the documentation, and put `"new"` in `sort`. The code is almost the same. Only the `params` dictionary changed. All it takes is copying the names you found in the documentation into the dictionary as keys. Your results will change as the data changes.

API documentation is full of unfamiliar terms at first. Don't try to understand all of it. Look for three things first: the address, the parameter table, and the examples.

It also helps to paste an example URL into your browser's address bar as is. A browser is an HTTP client too, so it shows you the JSON response right on the screen. When you use a weather API in [Appendix E](appendix-e-tool-calling.md), you'll read its documentation the same way.

## 11.5 Headers and Authentication {#s11-5}

Requests and responses carry **headers** in addition to the body. Like the sender and recipient written on an envelope, headers are information that travels separately from the contents. Let's send a request to Ollama (make sure Ollama is running) and look at the headers we send.

```{.python filename="s05_headers.py"}
"""See the headers you send, and how a key travels in a header."""

import requests

headers = {
    "User-Agent": "WillowCreekLibraryTutorial/1.0 (you@example.com)",
    "Authorization": "Bearer my-secret-key",
}
response = requests.get(
    "http://localhost:11434/v1/models", headers=headers, timeout=30
)

for name, value in response.request.headers.items():
    print(f"{name}: {value}")
```

```
python s05_headers.py
```

```
User-Agent: WillowCreekLibraryTutorial/1.0 (you@example.com)
Accept-Encoding: gzip, deflate
Accept: */*
Connection: keep-alive
Authorization: Bearer my-secret-key
```

`response.request.headers` holds the headers of the request we actually sent. You can see the two we put in and three more that `requests` added on its own.

- **User-Agent** says which program is making the request. Browsers put their own name and version here. Services that run for free, like Open Library, use this header to see who's using them and how much, and to get in touch if there's a problem.
- **Authorization** proves who you are. Cloud AI services use the **API key** in this header to identify the user, and to bill that user. `Bearer` is a fixed word that means "whoever holds this key."

The key you've passed in `OpenAI(api_key=AI_API_KEY)` since [Chapter 1](ch01-running-ai-on-your-computer.md) traveled in this very `Authorization` header. Ollama doesn't look at this header, which is why any value worked. If you send a request to a cloud service with no key, or the wrong one, you get a 401 response.

Over plain `http`, a key in a header is like a key taped to the outside of an envelope—anyone who intercepts the request can read it. Over encrypted `https`, the entire request (headers and body alike) travels inside an encrypted tunnel. That's why you always call cloud APIs over `https`, keep the key in `.env` as in [Chapter 10](ch10-from-notebook-to-project.md), and never print it or put it in Git. In [Chapter 20](ch20-deploying-to-the-cloud.md), you'll apply these rules to your web service.

## 11.6 AI Practice: Calling Ollama with requests Alone {#s11-6}

Now let's set aside the `openai` library you've been using since [Chapter 1](ch01-running-ai-on-your-computer.md) and send the AI a question with nothing but `requests`. You'll be doing by hand what the library has been doing for you. If you get a connection or timeout error, see the `requests` entries in [Appendix B](appendix-b-error-dictionary.md), [Section B.3](appendix-b-error-dictionary.md#sB-3).

```{.python filename="s06_ollama_raw.py"}
"""Call the AI with plain HTTP, without the openai library."""

import os

import requests
from dotenv import load_dotenv


def ask_ai_raw(prompt: str) -> str:
    url = os.environ["AI_BASE_URL"].rstrip("/") + "/responses"
    headers = {"Authorization": "Bearer " + os.environ["AI_API_KEY"]}
    body = {
        "model": os.environ["AI_MODEL"],
        "input": prompt,
        "reasoning": {"effort": "none"},
    }
    response = requests.post(url, json=body, headers=headers, timeout=600)
    response.raise_for_status()
    data = response.json()
    return data["output"][0]["content"][0]["text"]
```

- The URL is `AI_BASE_URL` from `.env` (`http://localhost:11434/v1/`) with `/responses` added on the end. (`rstrip("/")` first cuts off any slashes at the end of the setting, so it works whether or not you typed the last `/` in `.env`.) The `responses` in `client.responses.create()` was this path all along.
- The header holds `Authorization: Bearer key`, as in [Section 11.5](ch11-the-internet-and-apis.md#s11-5).
- The body is built as a dictionary and passed to `json=`. `requests` turns it into JSON and sends it. Notice that the key names are the same as the keyword argument names in `create()`.
- It's sent with `requests.post()`. Sending a question to the AI is a POST request.
- `timeout=600` (ten minutes) gives a local model on a slower computer plenty of time to answer.

```{.python filename="s06_ollama_raw.py"}
def main() -> None:
    load_dotenv()
    print(ask_ai_raw("What is a library? Answer in one sentence."))


if __name__ == "__main__":
    main()
```

```
python s06_ollama_raw.py
```

```
A library is an institution or facility that collects, organizes, and makes available a wide range of materials such as books, digital media, and other resources for public or institutional use through borrowing and research services.
```

We got an answer. But look at `data["output"][0]["content"][0]["text"]` on the last line of `ask_ai_raw()`. The answer sits inside the response JSON's `output` list, inside the first message's `content` list, in the `text` of the first piece. There's no key called `output_text` in the response JSON.

The `response.output_text` you've been using so comfortably since [Chapter 1](ch01-running-ai-on-your-computer.md) was a convenience the `openai` library built for you, by gathering up the text from deep inside. (If thinking mode is turned on, a thinking item can even appear ahead of the answer in `output`—another reason `output_text` is so handy.) The OpenAI documentation says so, too: "Some of our official SDKs include an `output_text` property ... for convenience." An **SDK** (software development kit) is a library like this, one that wraps an API to make it easier to use.

### What Comes Back from a Bad Request?

```{.python filename="s06_bad_request.py"}
"""What the server says when the request is wrong."""

import requests

url = "http://localhost:11434/v1/responses"
for body in [{"input": "hi"}, {"model": "no-such-model", "input": "hi"}]:
    response = requests.post(url, json=body, timeout=60)
    print(response.status_code, response.json()["error"]["message"])
```

```
python s06_bad_request.py
```

```
400 model is required
404 model 'no-such-model' not found
```

Leave out the model name, and you get a 400 (something's wrong with the request). Use a model that doesn't exist, and you get a 404 (there's no such thing). The reason is written inside `error` in the body.

It's the same text as the message of the `NotFoundError` the `openai` library raised in [Chapter 8](ch08-errors-and-modules.md). The library had been taking this response and turning it into an exception.

### That's Why We Use the SDK

Now that you've done it by hand, you can see everything the SDK was doing. It builds the URL, puts the key in a header, and turns the body into JSON. It digs the answer out from deep inside, turns status codes into the right exceptions, and, as you saw in [Chapter 8](ch08-errors-and-modules.md), tries again when something fails. That's why we normally use the SDK.

Still, knowing how it works underneath pays off. You can call services that have no SDK with `requests`, and when something goes wrong, you can look at the status code and the response body to find the cause. And in [Chapter 16](ch16-turning-your-ai-into-an-api.md), you'll build a server of your own, so you'll be on the receiving end of requests for a change. The URLs, POST requests, JSON bodies, and status codes from this chapter all show up again there.

## Summary

- A client makes a request, and a server responds. The rules for this are HTTP, and an API is the set of rules one program uses to ask another program for something. Ollama is a server too, on your own computer.
- A URL is made up of a scheme, a host (and port), a path, and a query string. GET fetches something, and POST sends something to be handled.
- In a status code, a first digit of 2 means success, 4 means a problem with the request, and 5 means a problem with the server.
- Send requests with `requests`. Pass queries with `params=` and JSON bodies with `json=`, always set a `timeout`, and check for failures with `raise_for_status()`.
- Headers are information that travels separately from the body. `User-Agent` says which program you are, and `Authorization` says who you are. API keys travel in that header, so keep them in `.env` and send them only over `https`.
- Calling the AI is a POST request too. `output_text` is a convenience the SDK adds, and the SDK takes care of the URL, headers, JSON, errors, and retries for you.

## Exercises

1. **Find a book by ISBN.** ★★☆ Open Library gives you information about a single book at the address `https://openlibrary.org/isbn/ISBN-number.json`. Write a function that takes an ISBN and returns a dictionary of the book's information, or returns `None` if it gets a 404. (Hint: check `if response.status_code == 404:` before calling `response.raise_for_status()`.) Remember to pass `headers=HEADERS` and `timeout=30`. Try it with `9780441172719` and `0000000000`.

2. **A search that says what went wrong.** ★★☆ Wrap the search from [Section 11.4](ch11-the-internet-and-apis.md#s11-4) in a function that returns a different message for a timeout (`requests.Timeout`), a failed connection (`requests.ConnectionError`), and a 4xx or 5xx status code (`requests.HTTPError`). (Hint: put `requests.Timeout` before `requests.ConnectionError`—`ConnectTimeout` inherits from both, so catching `ConnectionError` first would swallow connection timeouts.) Use `try` and `except` from [Chapter 8](ch08-errors-and-modules.md), and give the function a `url: str = SEARCH_URL` parameter so you can test it on purpose with an address where nothing is listening (`http://localhost:11999`).

3. **A staff pick card with real information.** ★★★ In [Chapter 2](ch02-values-and-variables.md), the AI made up that Darcy was Elizabeth's cousin in *Pride and Prejudice*. This time, first fetch the book's title, author, first publication year, and subjects from Open Library, and then ask the AI to write a staff pick card using only that information. (Hint: in Open Library's search API, the field name is singular `subject`, and it can be a long list—slice the first 5 or so.) Adapt `ask_ai_raw()` from [Section 11.6](ch11-the-internet-and-apis.md#s11-6) to also send `"instructions"` in the body for the system prompt. Compare the result with your card from [Chapter 2](ch02-values-and-variables.md). Also look for cases where the AI misreads the information even when you give it real facts.
