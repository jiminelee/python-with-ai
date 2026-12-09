# Appendix D: Python Syntax at a Glance

This appendix gathers the Python syntax you learned in this book in one place. When something slips your mind, look it up here. The right-hand column shows where you first learned it (`Ch. X Ex. Y` refers to chapter exercises). For the full explanation and examples, go back to that section.

## D.1 Values, Variables, and Operators {#sD-1}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Print to the screen | `print("Hello", name)` | 2.1 |
| Put a value in a variable | `loan_days = 21` | 2.3 |
| Basic math | `+`, `-`, `*`, `/` | 2.2 |
| Quotient and remainder | `500 // 20`, `500 % 20` | 2.2 |
| Powers | `2 ** 3` | 2.2 |
| Change a value and store it back | `count += 1` | 4.3 |
| Strings | `"Dune"`, `'Dune'` | 2.4 |
| Booleans (true or false) | `True`, `False` | 3.1 |
| Put values in a string (f-string) | `f"Due in {days} days"` | 2.4 |
| Set the digits after the decimal point | `f"{seconds:.1f}s"` | 8.3 |
| Take input | `name = input("Your name: ")` | 2.5 |
| Convert between types | `int("25")`, `float("3.5")`, `str(25)` | 2.4 |
| Check a value's type | `type(value)` | 2.2 |

## D.2 Conditions {#sD-2}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Compare | `==`, `!=`, `<`, `<=`, `>`, `>=` | 3.1 |
| And, or, not | `and`, `or`, `not` | 3.1 |
| Check whether something is in it | `"email" in member`, `source not in sources` | 5.1, 15.6 |
| Branch on a condition | `if ...:` / `elif ...:` / `else:` | 3.2 |
| Check truthiness (non-empty / non-zero) | `if title:`, `if not calls:` (empty strings, 0, empty lists, empty dicts, and `None` count as false) | 3.2 |
| Blocks | Indent four spaces, starting on the line after the colon (`:`) | 3.3 |
| Check for no value | `if result is None:` | 6.5, 14.3 |
| Inline conditional expression | `x if cond else y` | 3.2, App. A, E.5 |

## D.3 Lists and Loops {#sD-3}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Make a list | `books = ["Dune", "Emma"]` | 4.1 |
| Get an item by position (from 0) | `books[0]`, and the last one is `books[-1]` | 4.1 |
| Take a slice | `books[1:3]`, `messages[-6:]` | 4.1 |
| Length | `len(books)` | 4.1 |
| Add and remove | `books.append("Holes")`, `books.remove("Dune")` | 4.2 |
| Sort | `sorted(books)`, `sorted(scores, reverse=True)` | 4.2 |
| Loop over each item | `for book in books:` | 4.3 |
| Loop a set number of times | `for day in range(1, 6):` | 4.3 |
| A loop variable you won't use | `for _ in range(max_rounds):` | Ch. 12 Ex. 2, E.4 |
| Count by skipping ahead | `range(0, len(words), 200)` | 15.4 |
| Loop with numbers | `for number, book in enumerate(books, start=1):` | 4.3 |
| Loop over two lists in pairs | `for title, days in zip(titles, days_borrowed):` | 4.3 |
| Loop while a condition is true | `while True:` | 4.4 |
| Stop a loop | `break` | 4.4 |
| Skip only this round | `continue` | 4.4 |
| Build a list in one line | `[tag.strip() for tag in tags]` | 4.5 |
| Keep only the items that match | `[p for p in parts if p]` | 4.5 |
| Total and largest value | `sum(numbers)`, `max(numbers)` | 4.3 |

## D.4 Dictionaries, Tuples, and Sets {#sD-4}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Make a dictionary | `member = {"name": "Sam", "books_out": 2}` | 5.1 |
| Get or change a value | `member["name"]`, `member["books_out"] = 3` | 5.1 |
| Get a value that might be missing | `member.get("email")`, `member.get("email", "none")` | 5.1 |
| Loop over keys and values together | `for day, hours in HOURS.items():` | 5.2 |
| Tuples (groups that can't change) | `(score, source, text)` | 5.4 |
| Unpack tuples | `for score, source, text in hits:` | 5.4 |
| Sort a list of tuples by score (when score is first) | `sorted(scored, reverse=True)` | 5.4, 15.3 |
| Sets (collections with no repeats) | `set(tags)`, `{"get_hours", "get_events"}` | 5.4 |

## D.5 Functions {#sD-5}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Define a function | `def ask_ai(prompt: str) -> str:` | 6.1 |
| Hand back a value | `return answer` | 6.2 |
| Default values | `def explain(notice: str, reader: str = "a busy adult") -> str:` | 6.3 |
| Call with keyword arguments | `explain(notice, reader="a 10-year-old")` | 6.3 |
| Read `*args` and `**kwargs` | `def f(*args, **kwargs):` (takes any number of arguments) | 6.3 |
| Global and local variables | Variables made inside a function can't be seen outside it | 6.4 |
| Type hints | `def can_renew(used: int, has_hold: bool) -> bool:` | 6.5 |
| A value that might be missing | `str | None`, `return None` | 6.5 |
| Types for collections | `list[str]`, `dict[str, Chatbot]`, `list[dict]` | 6.5 |
| Generators | `yield piece` inside a function | 13.5 |
| A generator's type | `-> Iterator[str]` | 13.5 |

## D.6 Strings and Files {#sD-6}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Remove spaces at the start and end | `text.strip()` | 7.1 |
| Uppercase and lowercase | `text.lower()`, `text.upper()` | 7.1 |
| Split and join | `text.split(",")`, `" / ".join(tags)` | 7.1 |
| Replace | `text.replace("a", "b")` | 7.1 |
| Check how a string ends | `name.endswith(".txt")` | 17.5 |
| Read a file | `with open(path, encoding="utf-8") as file:` / `file.read()` | 7.2 |
| Write a file, or add to the end | `with open(path, "w", encoding="utf-8") as file:` (`"a"` to append) | 7.2 |
| Encoding | Always `encoding="utf-8"` | 7.3 |
| Save and read JSON | `json.dump(data, file)`, `json.load(file)` | 7.4 |
| Save readable JSON | `json.dump(data, file, ensure_ascii=False, indent=2)` | 7.5 |
| JSON strings | `json.dumps(data)`, `json.loads(text)` | 7.4 |
| Read CSV | `csv.DictReader(file)` | 7.4 |
| Turn bytes into text | `data.decode("utf-8")` | 14.4, 17.2 |

## D.7 Errors and Modules {#sD-7}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Catch an error | `try:` / `except ValueError:` | 8.2 |
| Catch several error types at once | `except (json.JSONDecodeError, KeyError):` | E.6 |
| Only when there's no error | `else:` | 8.2 |
| Always, at the end | `finally:` | 8.2 |
| Catch an error under a name | `except APIConnectionError as error:` | 8.5 |
| Raise an error | `raise ValueError("...")` | 8.5 |
| Bring in a module | `import json`, `from datetime import date` | 8.3 |
| Your own module | `settings.py` in the same folder -> `from settings import client` | 8.4 |
| Only when run directly | `if __name__ == "__main__":` | 8.4 |
| Environment variables | `os.environ["AI_MODEL"]`, `load_dotenv()` | 10.4 |
| Command-line arguments | `sys.argv[1]` | Ch. 10 Ex. 2 |

## D.8 Classes {#sD-8}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Define a class | `class Chatbot:` | 9.2 |
| Run code when an object is made | `def __init__(self, personality: str):` | 9.2 |
| Attributes | `self.messages = []` | 9.2 |
| Methods | `def ask(self, question: str) -> str:` | 9.3 |
| Make and use an object | `bot = Chatbot("...")`, `bot.ask("Hi")` | 9.2, 9.3 |
| Inheritance | `class EBook(Book):` | 9.4 |
| A method used only inside the class | Leading underscore by convention, as in `_remember()` | 13.6 |
| Read a decorator | `@app.get("/hello")` = "sign this function up" | 16.2 |

## D.9 Calling the AI (openai SDK) {#sD-9}

| What you want to do | How to write it | Learned in |
|---|---|---|
| The client | `OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)` | 1.6, 10.4 |
| List available models | `client.models.list()` | 12.2 |
| Ask a question | `client.responses.create(model=..., input=...)` | 1.6, 12.3 |
| Turn off thinking (Ollama) | `reasoning={"effort": "none"}` | 1.6 |
| Get the answer out | `response.output_text` | 1.6 |
| Instructions | `instructions="You are ..."` | 6.6, 13.2 |
| One message | `{"role": "user", "content": question}` | 5.5 |
| Send a conversation | `input=messages` | 5.5, 13.3 |
| How varied the answers are | `temperature=0` | 12.6 |
| Cap answer length and check cut-off | `max_output_tokens=limit`, `response.status == "incomplete" or response.usage.output_tokens >= limit` | 12.6 |
| Token counts | `response.usage.input_tokens`, `output_tokens`, `total_tokens` | 12.5 |
| Streaming | `stream=True`, `event.type == "response.output_text.delta"`, `event.delta` | 13.5 |
| Define a Pydantic model | `class Review(BaseModel):`, `Literal[...]`, `Field(ge=1, le=5)`, `Field(min_length=1, max_length=500)` | 14.3, 16.3 |
| Structured output | `client.responses.parse(..., text_format=Model)`, `response.output_parsed` | 14.3 |
| Validate a JSON string with Pydantic | `Model.model_validate_json(response.output_text)` | 14.3 |
| Tool calling | `tools=[...]`, `function_call`, `function_call_output` | E.2, E.3 |
| Embeddings | `client.embeddings.create(model=..., input=[...])`, `response.data[0].embedding` | 15.2 |

## D.10 Building an API Server (FastAPI) {#sD-10}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Make the server app | `app = FastAPI()` | 16.2 |
| A GET endpoint | `@app.get("/hello")` above a `def` | 16.2 |
| A POST endpoint | `@app.post("/chat")` above a `def` | 16.4 |
| A path parameter | `@app.get("/hours/{day}")`, `def hours(day: str)` | 16.2 |
| Receive an uploaded file | `def upload(file: UploadFile)` | 17.2 |
| Send back an error | `raise HTTPException(status_code=404, detail="...")` | 16.2 |
| Check the request body | `def chat(request: ChatRequest) -> ChatReply:` | 16.3, 16.4 |
| Send the answer in pieces | `response_class=StreamingResponse` and `yield` | 16.6 |
| Send a page from a folder | `app.frontend("/", directory="web")` | 16.8 |
| A random session ID | `str(uuid.uuid4())` | 16.7 |
| Run the server (in the terminal) | `fastapi dev file_name.py` | 16.2 |

## D.11 Calling APIs and Testing {#sD-11}

| What you want to do | How to write it | Learned in |
|---|---|---|
| Call a GET API | `requests.get(URL, params=..., headers=..., timeout=30)`, `response.raise_for_status()`, `response.json()` | 11.4 |
| Check an HTTP status code | `response.status_code` | 11.1 |
| Call a POST API from Python | `requests.post(URL, json=data, timeout=300)` | 11.6, 16.5 |
| Read a streamed answer | `stream=True`, `response.iter_content(chunk_size=None, decode_unicode=True)` | 16.6 |
| Check that something is true | `assert len(chunks) == 2` | 18.1 |
| A pytest test | A `def test_...() -> None:` function in a `test_...py` file, run with `pytest` | 18.1 |
| Test the server without starting it | `client = TestClient(app)`, `client.post(...)` | 18.2 |
| Upload a file in a test | `files={"file": ("notes.txt", b"...", "text/plain")}` | 18.2 |
| Let an AI grade an answer | `client.responses.parse(..., text_format=Verdict)` with a reference answer | 19.1 |
