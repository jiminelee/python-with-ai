# Appendix B: A Dictionary of Common Errors

Error messages look scary, but most of them tell you fairly precisely what went wrong and where. As you learned in [Chapter 8](ch08-errors-and-modules.md), start reading from the very last line. The first part of the last line is the kind of error, and the rest is the reason.

This appendix gathers the errors you're most likely to run into while following this book. Every error message shown here came from actually running code. In your messages, the variable names, file names, and line numbers may be different. Find the same kind of error and read its entry.

Most entries follow the same layout:

- **What it means** is what the error is telling you.
- **Common causes** are the reasons it tends to happen in this book's examples.
- **What to do** is what to try first.

## B.1 Python Syntax and Values {#sB-1}

### SyntaxError

```
SyntaxError: unterminated string literal (detected at line 1)
```

```
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```

- **What it means**: Python can't even read the code. The syntax is invalid.
- **Common causes**: A quotation mark that was never closed ([Chapter 2](ch02-values-and-variables.md)), `=` instead of `==` in an `if` ([Chapter 3](ch03-making-decisions.md)), a parenthesis that was never closed, a missing colon (`:`).
- **What to do**: Look at the line the message points to, and the line right above it. An unclosed parenthesis sometimes causes the error on the next line. When the message says "Maybe you meant," the suggestion is usually right.

### IndentationError, TabError

```
IndentationError: expected an indented block after 'if' statement on line 1
```

- **What it means**: Indentation is missing where it should be, or doesn't line up.
- **Common causes**: The line after an `if`, `for`, `def`, or `class` line isn't indented ([Chapter 3](ch03-making-decisions.md)). Copied code mixes tabs and spaces.
- **What to do**: Indent the lines inside the block by four spaces. You can check the indentation settings in the Status Bar at the bottom of VS Code.

### NameError

```
NameError: name 'pages_per_week' is not defined
```

- **What it means**: There's no variable or function with that name.
- **Common causes**: A typo in the name, or a difference in uppercase and lowercase ([Chapter 2](ch02-values-and-variables.md)). In a notebook, the cell that creates the variable wasn't run. A variable made inside a function is used outside it ([Chapter 6](ch06-functions.md)).
- **What to do**: Check the spelling. In a notebook, run the cells again in order from the top (**Run All**).

### TypeError

```
TypeError: can only concatenate str (not "int") to str
```

```
TypeError: days_to_finish() missing 1 required positional argument: 'pages_per_day'
```

```
TypeError: 'tuple' object does not support item assignment
```

- **What it means**: You asked a value to do something its type can't do.
- **Common causes**: Joining a string and a number with `+` ([Chapter 2](ch02-values-and-variables.md)), which you fix with `str()` or an f-string. Leaving out an argument to a function ([Chapter 6](ch06-functions.md)). Trying to change a tuple, which can't be changed ([Chapter 5](ch05-dictionaries-and-data-structures.md)).
- **What to do**: Look at the types named in the message (`str`, `int`, `tuple`), and check the real type with `print(type(value))`.

### ValueError

```
ValueError: invalid literal for int() with base 10: 'twenty'
```

- **What it means**: The type is right, but the value isn't suitable.
- **Common causes**: Converting text from `input()` with `int()` when the text isn't a number ([Chapter 8](ch08-errors-and-modules.md)).
- **What to do**: Catch it with `try` and `except ValueError`, as in [Chapter 8](ch08-errors-and-modules.md), and ask again.

### IndexError, KeyError

```
IndexError: list index out of range
```

```
KeyError: 'email'
```

- **What it means**: The list has no element at that position ([Chapter 4](ch04-lists-and-loops.md)), or the dictionary has no such key ([Chapter 5](ch05-dictionaries-and-data-structures.md)).
- **Common causes**: Forgetting that positions start at 0. A typo in a key name. JSON from the AI that doesn't have the key you expected.
- **What to do**: Check the length with `len()`. For a dictionary, use `get()`, which gives you `None` or a default value when the key is missing. If the missing key is `AI_BASE_URL` or `AI_MODEL`, see [Section B.2](appendix-b-error-dictionary.md#sB-2).

### AttributeError

```
AttributeError: 'Book' object has no attribute 'titel'
```

```
AttributeError: 'NoneType' object has no attribute 'upper'
```

- **What it means**: The object has no attribute or method by that name.
- **Common causes**: A typo in an attribute name ([Chapter 9](ch09-classes.md)). Calling a method on a value that's `None`, for example by using the result of a function that returns `None` when it can't find something ([Chapter 6](ch06-functions.md)) without checking it first.
- **What to do**: If you see `'NoneType'`, trace back to where the value became `None`. Add code that checks first, with `if value is None:`.

### ZeroDivisionError

```
ZeroDivisionError: integer division or modulo by zero
```

- **What it means**: You divided by zero ([Chapter 8](ch08-errors-and-modules.md)).
- **Common causes**: The user typed `0` for a value like `pages_per_day`, or your code divided by `len(items)` on an empty list.
- **What to do**: Check for zero before you divide.

## B.2 Files, Modules, and Settings {#sB-2}

### command not found / is not recognized

```
zsh: command not found: fastapi
'fastapi' is not recognized as an internal or external command
```

- **What it means**: Your terminal can't find the program you typed (`fastapi`, `pytest`, `uvicorn`, `ollama`, or `python`).
- **Common causes**: You haven't activated the chapter's virtual environment (`.venv`), you didn't install the chapter's libraries with `pip install -r requirements.txt`, or Ollama / Python isn't on your system `PATH` ([Section 1.8](ch01-running-ai-on-your-computer.md#s1-8)).
- **What to do**: Check that `(.venv)` shows up at the start of your terminal prompt ([Section 10.3](ch10-from-notebook-to-project.md#s10-3)). If it doesn't, activate `.venv` and try again. For `ollama`, restart the terminal after installing it.

### FileNotFoundError

```
FileNotFoundError: [Errno 2] No such file or directory: 'data/hours.txt'
```

- **What it means**: There's no file at that path ([Chapter 7](ch07-strings-and-files.md)).
- **Common causes**: A typo in the file name. Running from a different folder. A notebook looks for files starting from the folder the notebook is in, and a `.py` file starts from the terminal's working directory.
- **What to do**: In the terminal, move to the chapter's folder with `cd`, then run it ([Chapter 10](ch10-from-notebook-to-project.md)).

### UnicodeDecodeError

```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 3: unexpected end of data
```

- **What it means**: Python tried to read the text with one encoding (usually UTF-8, or on Windows your system's default encoding), but the file was saved some other way.
- **Common causes**: On Windows, calling `open()` without `encoding="utf-8"` when reading a UTF-8 file. Or a text file saved by an older program in a non-UTF-8 encoding (upload a file like that in [Chapter 17](ch17-final-project.md), and the server turns it down with "Save the file as UTF-8.").
- **What to do**: Always pass `encoding="utf-8"` to `open()` ([Section 7.3](ch07-strings-and-files.md#s7-3)). If the file itself isn't UTF-8, open it in VS Code, click the encoding shown in the bottom-right corner, and save it again with **Save with Encoding** > **UTF-8**.

### ModuleNotFoundError

```
ModuleNotFoundError: No module named 'openai'
```

- **What it means**: That library isn't installed.
- **Common causes**: Running without activating the virtual environment ([Chapter 10](ch10-from-notebook-to-project.md)). VS Code is using a different Python (kernel) ([Chapter 1](ch01-running-ai-on-your-computer.md)). You never ran `pip install -r requirements.txt`.
- **What to do**: Check that you see `(.venv)` at the start of the terminal prompt. For a notebook, check that the kernel in the top-right corner is the `.venv` in that folder. If you ran it with the **Run Python File** button, check that you picked the `.venv` with **Python: Select Interpreter** ([Section 10.3](ch10-from-notebook-to-project.md#s10-3)). Then install the libraries.

### ImportError

```
ImportError: cannot import name 'Chatbot' from 'chatbot'
```

- **What it means**: Python found the file or library, but not the specific name you tried to import from it.
- **Common causes**: A typo in the imported name, forgetting to save the other file after adding a function or class, or a file in the current folder having the same name as a library.
- **What to do**: Check the spelling of the name in both files and save your changes. In a notebook, restart the kernel after editing a `.py` module ([Section 8.4](ch08-errors-and-modules.md#s8-4)).

### When You Can't Activate the Virtual Environment (Windows PowerShell)

```
.venv\Scripts\Activate.ps1 cannot be loaded because running scripts is disabled on this system.
```

- **What it means**: PowerShell is blocking scripts from running, as a safety measure. The real message is longer than this and includes the path.
- **What to do**: As the box in [Section 10.3](ch10-from-notebook-to-project.md#s10-3) says, run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once, then activate again.

### KeyError: 'AI_BASE_URL'

```
KeyError: 'AI_BASE_URL'
```

- **What it means**: The environment variable `AI_BASE_URL` couldn't be found ([Chapter 10](ch10-from-notebook-to-project.md)).
- **Common causes**: You didn't copy `.env.example` to `.env`. The `.env` file is in a different folder. A typo in the name.
- **What to do**: Check that there's a `.env` file in that chapter's folder. From [Chapter 15](ch15-embeddings-and-rag.md) on, you need `AI_EMBED_MODEL` as well.

### JSONDecodeError

```
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

- **What it means**: Python tried to read something as JSON, but it isn't JSON.
- **Common causes**: You asked the AI for JSON, and it added something like "Sure! Here is the JSON:" in front ([Chapter 14](ch14-structured-output.md)). Or the model sent broken `arguments` to a tool ([Appendix E](appendix-e-tool-calling.md)).
- **What to do**: Use structured output (`responses.parse` or a JSON schema), as in [Chapter 14](ch14-structured-output.md), and check the result again with Pydantic. For tool arguments, catch the error and send it back to the model as text, as in [Section E.4](appendix-e-tool-calling.md#sE-4).

## B.3 Calling the AI {#sB-3}

These are errors from the `openai` library. The table in [Chapter 12](ch12-openai-compatible-api-basics.md) sorted them into errors that retrying might fix and errors it won't.

### APIConnectionError

```
openai.APIConnectionError: Connection error.
```

- **What it means**: Your code couldn't connect to the AI server.
- **Common causes**: Ollama isn't running. The address or port in `AI_BASE_URL` is wrong.
- **What to do**: Check that the Ollama app is running. See whether `ollama list` works in a terminal. Trying again after a moment may help (retrying, in [Chapter 8](ch08-errors-and-modules.md)).

### APITimeoutError

```
openai.APITimeoutError: Request timed out.
```

- **What it means**: The answer didn't arrive within the time limit you set. It's a kind of `APIConnectionError` ([Section 8.5](ch08-errors-and-modules.md#s8-5)).
- **Common causes**: A time limit that's too short. A slow computer, or other programs using a lot of memory. A prompt with no length limit, so the model writes for a long time.
- **What to do**: Set a length in the prompt, like "in one sentence." Close programs that use a lot of memory, like your browser. If it's still slow, switch to `qwen3.5:2b`, as [Chapter 1](ch01-running-ai-on-your-computer.md) explains.

### NotFoundError

```
openai.NotFoundError: Error code: 404 - model 'qwen3.5:4' not found
```

- **What it means**: There's no model by that name.
- **Common causes**: A typo in `AI_MODEL`. You haven't downloaded the model.
- **What to do**: Check the exact names of the models you've downloaded with `ollama list`. If the model isn't there, get it with `ollama pull model-name`. This is an error that retrying won't fix.

### BadRequestError (Context Limit or Unsupported Options)

```
openai.BadRequestError: Error code: 400 - request (6618 tokens) exceeds the available context size (4096 tokens), try increasing it
```

- **What it means**: The server rejected your request—either the text was longer than the model's context window ([Chapter 12](ch12-openai-compatible-api-basics.md)), or you sent an option the model doesn't support ([Section 20.2](ch20-deploying-to-the-cloud.md#s20-2), [Appendix A](appendix-a-openai.md)).
- **Common causes**: The conversation history got too long ([Chapter 13](ch13-prompts-and-conversations.md)). Too many chunks, or chunks that are too big, went into the RAG prompt ([Chapter 15](ch15-embeddings-and-rag.md)). Sending `temperature=0` or `reasoning={"effort": "none"}` to a cloud model that doesn't accept them.
- **What to do**: Limit the number of messages to remember ([Chapter 13](ch13-prompts-and-conversations.md)), reduce the number (`k`) and size of RAG chunks ([Chapter 15](ch15-embeddings-and-rag.md)), or omit the unsupported option for that model.

### RateLimitError

```
openai.RateLimitError: Error code: 429 - {'error': {'message': '...', 'code': 'rate_limit_exceeded'}}
```

- **What it means**: Status code 429. You sent requests to a cloud service too often, or you hit your spending limit ([Chapter 12](ch12-openai-compatible-api-basics.md), [Appendix A](appendix-a-openai.md)).
- **Common causes**: Sending many requests in a short loop, or reaching your monthly hard spend limit (or having no credit loaded on your account).
- **What to do**: If you sent requests too often, wait a moment and try again. If you hit your spending limit (`project_spend_limit_exceeded` or `organization_spend_limit_exceeded`) or ran out of prepaid credit (`insufficient_quota`), retrying won't help—check your billing balance and spend limit ([Section A.2](appendix-a-openai.md#sA-2)).

### AuthenticationError

```
openai.AuthenticationError: Error code: 401 - {'error': {'message': 'Incorrect API key provided...'}}
```

- **What it means**: Status code 401. The cloud service didn't accept your API key.
- **Common causes**: The key was copied wrong (including stray spaces before or after it). The key was revoked. `AI_BASE_URL` and the key belong to different services.
- **What to do**: Make a new key and put it in `.env` or the server's environment variables again. Ollama doesn't check keys, so you won't get this error with it.

### InternalServerError (and Ollama Out of Memory)

```
openai.InternalServerError: Error code: 500 - Internal Server Error
openai.InternalServerError: Error code: 500 - model requires more system memory (...) than is available
```

- **What it means**: Status code 500, 502, or 503 from the AI provider—or Ollama couldn't fit the model into your computer's free RAM.
- **Common causes**: A temporary outage or overload at a cloud provider, or running a local model on an 8 GB computer while a browser and other heavy apps are open.
- **What to do**: For a cloud outage, wait a moment and try again. If Ollama reports not enough system memory, close your browser and other apps, or switch to the smaller `qwen3.5:2b` model ([Section 1.8](ch01-running-ai-on-your-computer.md#s1-8)).

### requests.Timeout, requests.ConnectionError, requests.HTTPError

```
requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://openlibrary.org/isbn/0000000000.json
```

- **What it means**: An HTTP call made with `requests` failed—timed out, couldn't reach the server, or got a 4xx/5xx status code caught by `raise_for_status()` ([Chapter 11](ch11-the-internet-and-apis.md), [Appendix E](appendix-e-tool-calling.md)).
- **Common causes**: No internet connection, Ollama or your local server isn't running, a typo in the URL, or a public API rate limit (429).
- **What to do**: Check the URL and whether the target server is running. Wrap calls in `try / except requests.RequestException` so your program handles failures cleanly. If you catch them separately, put `except requests.Timeout:` before `except requests.ConnectionError:`—`ConnectTimeout` inherits from both.

## B.4 Data Validation and Testing {#sB-4}

### ValidationError

```
pydantic_core._pydantic_core.ValidationError: 1 validation error for Review
score
  Input should be less than or equal to 5 [type=less_than_equal, input_value=9, input_type=int]
    For further information visit https://errors.pydantic.dev/2.14/v/less_than_equal
```

- **What it means**: The data doesn't follow the rules of the Pydantic model ([Chapter 14](ch14-structured-output.md)).
- **How to read it**: The second line is the field with the problem (`score`), and the third line is the reason (it should be 5 or less, but got 9). If there are several problems, each field gets its own lines.
- **What to do**: If it's an answer from the AI, catch it and ask again, or return `None`, as in [Chapter 14](ch14-structured-output.md). Also check whether your rules are too strict.

### 422 Unprocessable Content (FastAPI)

```json
{"detail":[{"type":"string_too_short","loc":["body","message"],"msg":"String should have at least 1 character","input":"","ctx":{"min_length":1}}]}
```

- **What it means**: The request sent to the server doesn't follow the rules of the request model ([Chapter 16](ch16-turning-your-ai-into-an-api.md)). The server's function wasn't even called.
- **How to read it**: `loc` is where the problem is (the `message` in the request body), and `msg` is the reason.
- **What to do**: Compare the key names and values in the JSON you send with the request model. A single typo can give you a 422 saying a field is missing.

### AssertionError (Tests)

```
E       AssertionError: assert 'Feed the cat.' == 'Feed the dog.'
```

- **What it means**: An `assert` in a test wasn't true ([Section 18.1](ch18-testing-and-evaluating.md#s18-1)). pytest shows both values on the lines starting with `E`.
- **What to do**: Decide which one is wrong, the code or the test. A failing test means the two disagree, not always that the code is broken.

### Tests Call the Real AI, or Fail When Ollama Is Off

- **What it means**: The fake AI wasn't in place when the service was imported ([Section 18.2](ch18-testing-and-evaluating.md#s18-2)).
- **What to do**: Put `settings.client = FakeClient()` above `from main import app`. `ai.py` runs `from settings import ... client` when it's first loaded, so the order matters.

## B.5 Web Servers {#sB-5}

### When the Port Is Already in Use

```
ERROR:    [Errno 48] error while attempting to bind on address ('127.0.0.1', 8000): address already in use
```

- **What it means**: Another program is already using that port, so the server can't start. The message above is what macOS shows (`Errno 48`). On Linux/WSL it shows `Errno 98`, and on Windows it says that only one usage of each socket address is normally permitted. Either way, it names the address and port it couldn't use.
- **Common causes**: The same server is already running in another terminal. You closed the window of a server you started earlier without stopping it.
- **What to do**: Stop the server you started first by pressing **Ctrl+C** in its terminal. If you can't find it, start the new one on a different port, like `--port 8001`.

### 404 Not Found, 405 Method Not Allowed (FastAPI)

```
"GET /chat HTTP/1.1" 405 Method Not Allowed
```

- **What it means**: 404 means there's no endpoint at that address. 405 means the address exists, but it doesn't accept that method (GET or POST) ([Chapter 16](ch16-turning-your-ai-into-an-api.md)).
- **Common causes**: A typo in the address. Opening an endpoint made with `@app.post` from the browser's address bar, which sends a GET.
- **What to do**: Check the endpoint's address and method on `/docs`.

### 500 Internal Server Error (FastAPI)

```
"POST /chat HTTP/1.1" 500 Internal Server Error
```

- **What it means**: Your Python code raised an unhandled exception while handling a request. FastAPI returns a `500` to the browser and prints the full Python traceback in the server's terminal.
- **Common causes**: A bug in an endpoint function, a missing key or attribute, or an uncaught AI error (such as Ollama being off in a step that doesn't have an exception handler yet).
- **What to do**: Look at the last line of the traceback in the server's terminal, then look up that Python exception (such as `KeyError` or `APIConnectionError`) in Sections B.1 through B.4.

### 503 Service Unavailable, 504 Gateway Timeout (Our Server)

```json
{"detail":"The AI isn't answering."}
```

- **What it means**: Our server is running, but the AI it calls isn't answering (503). 504 means the AI took too long ([Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4)).
- **Common causes**: Ollama is off. `AI_BASE_URL` in `.env` is wrong. Loading the model for the first time is taking a long time.
- **What to do**: Start Ollama, check `.env`, and send the request again. If the server's terminal shows more details, read those too.

## B.6 The Chat Page {#sB-6}

The chat page in `web/` is JavaScript, and its errors don't show up in your terminal. They appear in the **Console** of the browser's developer tools ([Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8)). In Chrome or Edge, press **Ctrl+Shift+J** on Windows, or **Command+Option+J** on a Mac.

### Can't reach the server. Is it running?

- **What it means**: The page couldn't talk to the server at all. The page shows this message itself when its request fails.
- **Common causes**: The server isn't running, or it stopped with an error. You opened `index.html` as a file instead of through the server.
- **What to do**: Start the server (`fastapi dev server.py` or `fastapi dev main.py`) and open the page at `http://127.0.0.1:8000`. If the server's terminal shows a traceback, fix that first.

### Something went wrong: 422 (or 500, 503)

- **What it means**: The server answered, but with an error status code. 422 means the request didn't fit the request model. 500 means an error inside the server. 503 means the AI isn't answering. (In [Chapter 17](ch17-final-project.md)'s page, unexpected errors show `"Something went wrong. Please try again."` without the status code.)
- **What to do**: Read the server's terminal. Each request shows up there as a line like `"POST /chat/stream HTTP/1.1" 422` (or `/ask/stream` in [Chapter 17](ch17-final-project.md)), and a 500 comes with a traceback. Then look up the status code or traceback error in this appendix.

### A Red Line in the Console After You Changed the Page

```
TypeError: Cannot set properties of null (setting 'textContent')
```

- **What it means**: Something in `chat.js` (or `app.js` in [Chapter 17](ch17-final-project.md)) couldn't find a part of the page, or a name is misspelled. It's the browser's version of Python's `AttributeError` or `NameError`.
- **Common causes**: You changed an `id="..."` in `index.html` (like `id="messages"`), so `chat.js` or `app.js` can't find it anymore. You changed something inside `<` and `>` instead of the words between them.
- **What to do**: Undo your last change (**Ctrl+Z**, or **Command+Z** on a Mac), save, and reload the page. Change only the words between the tags.

### Blocked by CORS Policy

```
Access to fetch at 'http://127.0.0.1:8000/chat' from origin 'http://localhost:5500' has been blocked by CORS policy: ...
```

- **What it means**: The page came from one address, and the API is at another. The API didn't say that address is allowed (the box at the end of [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8)).
- **What to do**: Send the page and the API from the same server with `app.frontend()`, as in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8). If they really must be separate, see "CORS (Cross-Origin Resource Sharing)" in FastAPI's documentation.

## B.7 When Nothing Fails but Something Is Wrong {#sB-7}

The hardest problems to track down are the ones with no error, only strange results.

- **The AI gives answers that sound right but are wrong.** Small models make up what they don't know. Put the facts it needs in the prompt ([Chapter 13](ch13-prompts-and-conversations.md)), or find the documents and put those in ([Chapter 15](ch15-embeddings-and-rag.md)). Show the sources along with the answer.
- **The answer has been going for minutes.** If the prompt doesn't set a length or format, a small model may keep writing without stopping. Add a limit, like "in one sentence."
- **The search results are way off.** Check that you followed the embedding model's prefix rule ([Chapter 15](ch15-embeddings-and-rag.md)). Also check that documents and questions are embedded with the same model, and that you rebuilt the vectors after changing models.
- **I restarted the server, and the uploaded files and conversations are gone.** That's normal. The servers in this book keep them only in memory ([Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4), [Chapter 20](ch20-deploying-to-the-cloud.md)).
