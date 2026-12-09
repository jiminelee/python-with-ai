# Chapter 18: Testing and Evaluating Your Service

Library Q&A works. You've asked it questions, read the answers, and watched the right sources show up.

But think about what happens next week. You change the upload limit, or tidy up a function, or try a different model. Does everything still work? To find out, you'd have to click through the whole service again, and read every answer again, and you'd have to remember what the right answers were.

Professional developers don't check by hand every time. They write code that checks their code. In this chapter, you'll do the same in two ways:

- **Tests** check the parts whose results never change, like "an empty question gets turned down." They run in a second, without the AI.
- **Evaluation** checks the part that does change: the AI's answers. You'll give the service a list of questions with known answers and score what comes back.

Along the way, you'll find mistakes that looked fine at first glance. That's the point. [Chapter 19](ch19-grading-comparing-and-staying-safe.md) picks up from here with an AI grader, a model comparison, and a safety experiment.

Here's what you'll learn:

- How to check your code with `assert` and pytest
- How to test the server with a fake AI
- How to score the AI's answers with an evaluation set

> **How to read this chapter.** Tests and evaluation are both new ideas, so don't try to take them in at once. If you need a break, stop after [Section 18.1](ch18-testing-and-evaluating.md#s18-1) once `pytest` passes on your computer. [Section 18.3](ch18-testing-and-evaluating.md#s18-3) builds on the fake AI from [Section 18.2](ch18-testing-and-evaluating.md#s18-2), so read that one before it.

The examples for this chapter are in `companion/ch18/`. The folder holds Library Q&A from [Chapter 17](ch17-final-project.md), unchanged, plus the files that check it. Set it up the way [Appendix F](appendix-f-chapter-setup.md) describes. This chapter's `requirements.txt` adds one library, `pytest`.

## 18.1 Testing with assert and pytest {#s18-1}

Let's start with the smallest piece of the service: `chunk_text()` from [Chapter 17](ch17-final-project.md), which splits a file into chunks. You know what it should do. Two paragraphs should become two chunks, each chunk should keep the file's name as its source, and an empty file should give no chunks at all.

Python has a statement for writing down "this should be true": `assert`.

```{.python filename="s01_assert.py"}
"""Check chunk_text() with assert: say what should be true."""

from chunking import chunk_text

chunks = chunk_text("notes", "Water the fern.\n\nFeed the cat.")
assert len(chunks) == 2
assert chunks[0] == {"source": "notes", "text": "Water the fern."}
assert chunk_text("notes", "") == []
print("All checks passed.")
```

```
python s01_assert.py
```

```
All checks passed.
```

`assert` is followed by something that's either true or false, like the conditions you wrote after `if` in [Chapter 3](ch03-making-decisions.md). If it's true, nothing happens and the program moves on. If it's false, Python stops with an `AssertionError`. So when all three `assert` lines pass, the last line prints its message.

Let's see a failure. Change `== 2` to `== 3` in the first `assert` and run it again:

```
Traceback (most recent call last):
  File ".../ch18/s01_assert.py", line 6, in <module>
    assert len(chunks) == 3
           ^^^^^^^^^^^^^^^^
AssertionError
```

The traceback points at the line that wasn't true. (Change it back before you go on.)

A check like this is called a **test**: code that writes down "doing this should give this result." `s01_assert.py` works, but it has a problem. It stops at the first failure, so you never learn whether the checks after it would have passed. And as you write more checks, you'll want them sorted into groups with names.

That's what **pytest** is for. It's the testing tool most Python programmers use, and it's in this chapter's `requirements.txt`. pytest has two naming rules, and they're the whole setup:

- Put tests in files whose names start with `test_`, like `test_chunking.py`.
- Write each test as a function whose name starts with `test_`.

Here are the same checks, and one more, as pytest tests:

```{.python filename="test_chunking.py"}
"""Tests for chunking.py. Run them with: pytest"""

from chunking import chunk_text, split_words


def test_one_chunk_per_paragraph() -> None:
    chunks = chunk_text("notes", "Water the fern.\n\nFeed the cat.")
    assert len(chunks) == 2
    assert chunks[1]["text"] == "Feed the cat."


def test_every_chunk_keeps_its_source() -> None:
    chunks = chunk_text("notes", "One.\n\nTwo.\n\nThree.")
    for chunk in chunks:
        assert chunk["source"] == "notes"


def test_empty_text_gives_no_chunks() -> None:
    assert chunk_text("notes", "") == []


def test_long_paragraph_is_split() -> None:
    text = "word " * 450
    pieces = split_words(text, max_words=200)
    assert len(pieces) == 3
    assert len(pieces[0].split()) == 200
```

Each function checks one thing, and its name says what. The last test makes a paragraph of 450 words and checks that `split_words()` cuts it into three pieces, starting with 200 words. That's the rule from [Section 15.4](ch15-embeddings-and-rag.md#s15-4) that keeps chunks small enough for the embedding model.

There's no `if __name__ == "__main__":` block, and nothing in the file calls these functions. pytest finds them by their names and calls them for you. To run them, type `pytest` and the name of the file:

```
pytest test_chunking.py
```

```
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0
rootdir: .../companion/ch18
collected 4 items

test_chunking.py ....                                                    [100%]

============================== 4 passed in 0.01s ===============================
```

Each dot is a test that passed. (The first lines show your computer's system and versions, so yours will look a little different.)

Now let's see what a failure looks like. We changed `"Feed the cat."` to `"Feed the dog."` in the first test:

```
test_chunking.py F...                                                    [100%]

=================================== FAILURES ===================================
_________________________ test_one_chunk_per_paragraph _________________________

    def test_one_chunk_per_paragraph() -> None:
        chunks = chunk_text("notes", "Water the fern.\n\nFeed the cat.")
        assert len(chunks) == 2
>       assert chunks[1]["text"] == "Feed the dog."
E       AssertionError: assert 'Feed the cat.' == 'Feed the dog.'
E         
E         - Feed the dog.
E         ?          ^^^
E         + Feed the cat.
E         ?          ^^^

test_chunking.py:9: AssertionError
=========================== short test summary info ============================
FAILED test_chunking.py::test_one_chunk_per_paragraph - AssertionError: asser...
========================= 1 failed, 3 passed in 0.02s ==========================
```

The `F` marks the test that failed, and the other three still ran. Under **FAILURES**, the line starting with `>` is the `assert` that wasn't true. The lines starting with `E` show both values, so you can see what came back (`'Feed the cat.'`) and what the test expected (`'Feed the dog.'`). A plain `assert` only said `AssertionError`. pytest tells you why.

Here the test was wrong, not the code. That happens too. A failing test means "the code and the test disagree," and it's your job to decide which one is right.

## 18.2 Testing the Server with a Fake AI {#s18-2}

Now let's test the server's rules: an empty question gets a 422, a PDF gets turned down, a file that's too big gets a 413. You checked all of these by hand in [Section 17.5](ch17-final-project.md#s17-5).

There's a catch. The moment Python imports `qa.py`, it builds the guide's vector store, and that calls the embedding model ([Section 17.2](ch17-final-project.md#s17-2)). So does every question. If tests call the real AI, they need Ollama running, they're slow, and their results change from run to run. In the cloud, they'd cost money too.

But the rules we want to test have nothing to do with the AI. A PDF should be turned down no matter what the AI would have said. So for tests, let's swap the AI for a fake one that answers instantly and the same way every time.

```mermaid
flowchart LR
    subgraph real["Normal run"]
        direction LR
        S1["Library Q&A<br/>(main.py, qa.py)"] --> A1["ai.py"] --> O["Ollama<br/>slow, answers vary"]
    end
    subgraph test["Test run"]
        direction LR
        S2["Library Q&A<br/>(main.py, qa.py)"] --> A2["ai.py"] --> F["FakeClient<br/>instant, always the same"]
    end
```
*Figure 18-1: The service is the same in both runs. Only the client at the end of the line changes. Because every call to the AI goes through `ai.py` ([Chapter 17](ch17-final-project.md)), there's one place to swap.*

### A Fake AI Client

Our code uses only two things from the `openai` client: `client.embeddings.create()` in `embed()`, and `client.responses.create()` in `stream_answer()`. A fake only needs to have those, and to return objects with the attributes our code reads (`.data`, `.embedding`, `.type`, and `.delta`). You can build that with the classes from [Chapter 9](ch09-classes.md):

```{.python filename="fake_ai.py"}
"""A fake AI client for tests: fixed answers, no Ollama needed.

It has only the parts our code uses:
client.embeddings.create() and client.responses.create().
"""


class FakeItem:
    def __init__(self, embedding: list[float]):
        self.embedding = embedding


class FakeEmbeddingResponse:
    def __init__(self, data: list[FakeItem]):
        self.data = data


class FakeEvent:
    def __init__(self, delta: str):
        self.type = "response.output_text.delta"
        self.delta = delta


class FakeEmbeddings:
    def create(self, model: str, input: list[str]) -> FakeEmbeddingResponse:
        # Every text gets the same small vector. Tests don't check search.
        return FakeEmbeddingResponse([FakeItem([1.0, 0.0]) for _ in input])


class FakeResponses:
    def create(self, model: str, instructions: str, input: str,
               temperature: float = 0, reasoning: dict | None = None,
               stream: bool = True) -> list[FakeEvent]:
        return [FakeEvent("This is "), FakeEvent("a fake answer.")]


class FakeClient:
    def __init__(self):
        self.embeddings = FakeEmbeddings()
        self.responses = FakeResponses()
```

- `FakeClient` has an `embeddings` attribute and a `responses` attribute, the same as the real client. Each one has a `create()` method that takes the same arguments our code passes.
- `FakeEmbeddings.create()` gives every text the same tiny vector. Search results won't mean anything, but that's fine. These tests aren't about search.
- `FakeResponses.create()` returns a list of two events. `stream_answer()` loops over the stream it gets back and reads `event.type` and `event.delta`. A list of `FakeEvent` objects works for that loop, too.

Python doesn't check what class an object comes from. When your code says `client.embeddings.create(...)`, Python only checks that the object has an `embeddings` attribute with a `create()` method. That's why a fake can stand in for the real thing.

### Putting the Fake in Place

Here's the start of `test_api.py`:

```{.python filename="test_api.py"}
"""Tests for the Library Q&A server, with a fake AI. Run with: pytest"""

import settings
from fake_ai import FakeClient

# Swap in the fake before the service is imported. ai.py takes the
# client from settings when it's imported, so the order matters.
settings.client = FakeClient()

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
```

- `settings.client = FakeClient()` replaces the client in the `settings` module with the fake.
- The order matters, and it's unusual. If this part feels fiddly, copy the pattern for now: swap in the fake first, import the app after. Here's why it works. Normally all the `import` lines go at the top. But `ai.py` does `from settings import ... client`, which takes whatever `settings.client` is at the moment `ai.py` is imported. So the fake has to be in place before `main` is imported (which imports `qa`, which imports `ai`). If you move `from main import app` above the swap—or let a code formatter auto-sort the imports to the top—the tests will call the real AI again. Because pytest runs all `test_*.py` files in one Python process, any new test file you add must swap in the fake before importing `qa` or `main` too (in larger test suites, pytest's `conftest.py` file handles setup like this once for every test file).
- `TestClient` comes with FastAPI. It sends requests to your `app` directly, without starting a server. You use it like `requests`: `client.post()`, `client.get()`, `.status_code`, and `.json()`. FastAPI's Testing guide pairs `TestClient` with pytest.

### Testing the Rules

```{.python filename="test_api.py"}
def test_empty_question_is_turned_down() -> None:
    response = client.post("/ask", json={"session_id": "sam", "question": ""})
    assert response.status_code == 422


def test_pdf_is_turned_down() -> None:
    files = {"file": ("notes.pdf", b"%PDF-1.4", "application/pdf")}
    response = client.post("/documents/sam", files=files)
    assert response.status_code == 400
    assert response.json()["detail"] == "Upload a .txt file."


def test_big_file_is_turned_down() -> None:
    files = {"file": ("big.txt", b"word " * 5_000, "text/plain")}
    response = client.post("/documents/sam", files=files)
    assert response.status_code == 413
```

- The first test sends an empty question to `/ask`. The `Question` model turns it down with a 422 before our function runs.
- To upload a file, you pass `files=` with the field name `"file"`, the same name the page uses ([Section 17.4](ch17-final-project.md#s17-4)). The value is the file name, the file's contents, and its media (MIME) type, such as `"application/pdf"` or `"text/plain"`.
- `b"%PDF-1.4"` is a **bytes** value. The `b` in front means "these are raw bytes, not text." Uploaded files arrive as bytes, which is why [Section 17.2](ch17-final-project.md#s17-2) had to `.decode("utf-8")` them.
- `b"word " * 5_000` is 25,000 bytes, more than the 20,000-byte limit.

### Testing How the Parts Work Together

Tests can also check that the parts fit together, the way a visitor would use them:

```{.python filename="test_api.py"}
def test_each_visitor_sees_only_their_files() -> None:
    files = {"file": ("plants.txt", b"Water the fern.", "text/plain")}
    client.post("/documents/robin", files=files)
    robin = client.get("/documents/robin").json()["documents"]
    alex = client.get("/documents/alex").json()["documents"]
    assert "plants" in robin
    assert "plants" not in alex


def test_ask_returns_the_answer_and_sources() -> None:
    question = {"session_id": "sam", "question": "Is there Wi-Fi?"}
    data = client.post("/ask", json=question).json()
    assert data["answer"] == "This is a fake answer."
    assert len(data["sources"]) > 0
```

- The first test checks point 5 of the design in [Section 17.1](ch17-final-project.md#s17-1): Robin's file shows up in Robin's list and not in Alex's. (Every test in this file shares the same in-memory `qa` state, so each one uses its own session ID.)
- The second test asks a question and checks that the answer is the fake's answer and that some sources came back. It doesn't check whether the answer is good. It checks that the search, the prompt, the AI call, and the response model are all connected.

Now run every test in the folder. With no file name, pytest finds every `test_` file on its own:

```
pytest
```

```
collected 9 items

test_api.py .....                                                        [ 55%]
test_chunking.py ....                                                    [100%]

============================== 9 passed in 0.57s ===============================
```

Nine tests in about half a second, and Ollama doesn't even need to be running. Try it: quit Ollama and run `pytest` again. They all still pass. Get in the habit of running `pytest` every time you change the service. If something you didn't mean to touch breaks, you'll know in a second instead of a week later.

(You still need `.env` in the folder, because `settings.py` reads it on import.)

Tests like these have a limit, though. They check the rules around the AI, never the AI itself. Whether the answers are right needs a different kind of check.

## 18.3 Evaluating the Answers {#s18-3}

You can't write `assert answer == "..."` for an AI. The wording changes with the model, the prompt, and sometimes from run to run. But you can check whether an answer contains the fact it must have. "How long can I borrow a book?" isn't answered unless the answer says 21 days, however it's worded.

A list of questions with what their answers must contain is called an **evaluation set**. Ours is a CSV file, like the loan records in [Chapter 7](ch07-strings-and-files.md). Here are its first rows:

```
question,must_include,must_not_include,source,reference
How long can I borrow a book?,21 days|three weeks,14 days|two weeks,Borrowing and Renewals,Most items can be borrowed for 21 days.
How many items can I borrow at once?,10 items|ten items|up to 10,,Borrowing and Renewals,You can borrow up to 10 items at a time.
Do you charge late fees?,no late fees|not charge|doesn't charge|don't charge,"yes, we charge|yes, the library charges",Borrowing and Renewals,"No, the library doesn't charge late fees."
```

- `must_include` lists phrases a right answer has to contain. The `|` separates choices, because there's more than one way to say "21 days."
- `source` is the section of the guide the answer should come from. For questions the guide doesn't cover, like "Can I bring my dog?", it's `none`, and the right answer is "I don't know."
- `must_not_include` is phrases that mean the answer is wrong. The first evaluation below doesn't use it yet. You'll see why it's there in a moment.
- `reference` is a right answer in one sentence, written by a person. You'll use it in [Chapter 19](ch19-grading-comparing-and-staying-safe.md).

The file has 16 questions. Twelve ask for a single fact, like the Wi-Fi network's name. The last four take a little thinking, like "Is the library open at 18:00 on a Saturday?", where the model has to compare 18:00 with the closing time.

Here's a first evaluation. First, a function that checks for the phrases:

```{.python filename="s03_evaluate.py"}
"""Ask every question in eval_questions.csv and score the answers."""

import csv
import time

from qa import answer_stream, search, sources_of
from settings import AI_MODEL


def has_fact(answer: str, must_include: str) -> bool:
    answer = answer.lower()
    for phrase in must_include.split("|"):
        phrase = phrase.strip().lower()
        if phrase and phrase in answer:
            return True
    return False
```

`has_fact()` turns the answer into lowercase, splits `must_include` at each `|`, and returns `True` if any of the phrases is in the answer. And here's the loop that asks every question:

```{.python filename="s03_evaluate.py"}
def evaluate(path: str) -> None:
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    facts = 0
    sources = 0
    start = time.time()
    for row in rows:
        hits = search("eval", row["question"])
        answer = ""
        for piece in answer_stream(row["question"], hits):
            answer += piece
        fact_ok = has_fact(answer, row["must_include"])
        source_ok = (
            row["source"] == "none" or row["source"] in sources_of(hits)
        )
        if fact_ok:
            facts += 1
        if source_ok:
            sources += 1
        mark = "ok  " if fact_ok and source_ok else "MISS"
        print(f"{mark} {row['question']}")
        if not fact_ok:
            print(f"     answer: {answer}")
        if not source_ok:
            print(f"     sources: {sources_of(hits)}")
    seconds = time.time() - start
    print(f"\nModel: {AI_MODEL}")
    print(f"Facts: {facts}/{len(rows)}, sources: {sources}/{len(rows)}")
    print(f"Time: {seconds:.0f} seconds")


if __name__ == "__main__":
    evaluate("eval_questions.csv")
```

- For each row, it searches and writes an answer with the same functions the server uses ([Section 17.3](ch17-final-project.md#s17-3)). The session ID `"eval"` has no uploads, so only the guide is searched.
- `source_ok` checks whether the expected source is among the sources—or passes automatically when `row["source"]` is `"none"`, since vector search always returns its top three chunks even when none of them answers the question.
- Each question gets `ok` or `MISS`. For a miss, it prints the answer or the sources, so you can see what went wrong.
- At the end, it prints the model's name, the two scores, and how long it all took.

```
python s03_evaluate.py
```

```
Library guide ready: 17 chunks
ok   How long can I borrow a book?
ok   How many items can I borrow at once?
ok   Do you charge late fees?
ok   What time do you close on Friday?
ok   Are you open on Sundays?
ok   What do I need to get a library card?
ok   What day is Story Time?
ok   What is the Wi-Fi network called?
ok   How long do you keep lost items?
ok   When can I donate books?
ok   Can I bring my dog?
ok   Do you sell coffee?
ok   Is the library open at 18:00 on a Saturday?
ok   My book is 20 days late. Can I borrow something new?
ok   Can I renew a book that someone else has on hold?
ok   How many friends can I bring to a study room?

Model: qwen3.5:4b
Facts: 16/16, sources: 16/16
Time: 104 seconds
```

Sixteen out of sixteen. Time to celebrate?

Not yet. A score is only as good as the check behind it, so we read every answer ourselves. Two of them were wrong:

```
Is the library open at 18:00 on a Saturday?
Yes, the library is open at 18:00 on a Saturday. The excerpts state that it operates from 9:00 to 17:00 on Saturdays, which means it closes at 5:00 PM. Therefore, it is not open at 6:00 PM.

My book is 20 days late. Can I borrow something new?
Yes, you can borrow something new because your book is only 20 days late. The policy states that you cannot borrow new items if an item is more than 14 days overdue. You must return the overdue item before borrowing anything else.
```

The first answer starts with "Yes" and ends with "it is not open." The second says "yes" even though 20 days is more than 14. Both passed because they contain the right phrases (`closes at 5:00 PM` and `cannot borrow`), only in the wrong place. The model quoted the rule correctly and then got the conclusion backward. That's a common kind of mistake for small models, and it's exactly the kind a phrase check misses.

So let's also look for phrases that mean "wrong." That's the `must_not_include` column. For the Saturday question, it lists `yes, the library is open`. For the overdue question, it lists `yes, you can`. Here's the new check:

```{.python filename="s03_evaluate_strict.py"}
"""Score the answers again, this time also looking for wrong claims."""

import csv
import time

from qa import answer_stream, search, sources_of
from settings import AI_MODEL


def contains_any(text: str, phrases: str) -> bool:
    if not phrases:
        return False
    text = text.lower()
    for phrase in phrases.split("|"):
        phrase = phrase.strip().lower()
        if phrase and phrase in text:
            return True
    return False


def is_right(answer: str, row: dict) -> bool:
    if contains_any(answer, row["must_not_include"]):
        return False
    return contains_any(answer, row["must_include"])
```

- `contains_any()` is `has_fact()` with a more general name, because now it looks for two kinds of phrases. It also has one new line at the top. Many rows have an empty `must_not_include`, and `"".split("|")` gives `[""]`, a list holding one empty string. An empty string is "in" every string, so without `if not phrases: return False`, every answer would count as wrong. This trips up a lot of people.
- `is_right()` says an answer is right only if it has none of the wrong phrases and at least one of the right ones.

The loop is the same, except that it counts one score and prints only the misses:

```{.python filename="s03_evaluate_strict.py"}
def evaluate(path: str) -> None:
    with open(path, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    right = 0
    start = time.time()
    for row in rows:
        hits = search("eval", row["question"])
        answer = ""
        for piece in answer_stream(row["question"], hits):
            answer += piece
        source_ok = (
            row["source"] == "none" or row["source"] in sources_of(hits)
        )
        if is_right(answer, row) and source_ok:
            right += 1
        else:
            print(f"MISS {row['question']}")
            print(f"     answer: {answer}")
            print(f"     sources: {sources_of(hits)}")
    seconds = time.time() - start
    print(f"\nModel: {AI_MODEL}")
    print(f"Right: {right}/{len(rows)}")
    print(f"Time: {seconds:.0f} seconds")


if __name__ == "__main__":
    evaluate("eval_questions.csv")
```

```
python s03_evaluate_strict.py
```

```
Library guide ready: 17 chunks
MISS Is the library open at 18:00 on a Saturday?
     answer: Yes, the library is open at 18:00 on a Saturday. The excerpts state that it operates from 9:00 to 17:00 on Saturdays, which means it closes at 5:00 PM. Therefore, it is not open at 6:00 PM.
     sources: ['Opening Hours', 'Donations']
MISS My book is 20 days late. Can I borrow something new?
     answer: Yes, you can borrow something new because your book is only 20 days late. The policy states that you cannot borrow new items if an item is more than 14 days overdue. You must return the overdue item before borrowing anything else.
     sources: ['Borrowing and Renewals']

Model: qwen3.5:4b
Right: 14/16
Time: 104 seconds
```

Now the score is honest: 14 out of 16. Both misses found the right source. The search did its job, and the mistakes happened when the model reasoned about what it found. That tells you where to look if you want to do better: the prompt or the model, not the search.

A few habits to take from this:

- *A score is a smoke alarm, not a verdict.* It tells you when to look. When you change something, read the answers again, at least the ones that changed.
- *Turn every mistake you find into a check.* Each time you read an answer that's wrong, add a phrase to `must_not_include` or a new question to the file. The evaluation set grows with your service.
- *Run it after every change to the prompt or the model.* Then you'll know whether the change helped, instead of guessing.

## Summary

- A test is code that checks your code. `assert` stops with an `AssertionError` when something that should be true isn't.
- pytest runs every function whose name starts with `test_` in files whose names start with `test_`. It keeps going after a failure and shows both values when an `assert` fails.
- Test the rules around the AI with a fake AI. A fake only needs the methods and attributes your code uses. Put it in place before the code that uses the client is imported.
- FastAPI's `TestClient` sends requests to your app without starting a server. Upload files in tests with `files=`.
- An evaluation set lists questions with what their answers must and must not contain. Score the answers with it, and read them too: a phrase check can pass a wrong answer.
- Run the same evaluation after every change to the prompt or the model, and turn each mistake you find into a new check.

## Exercises

1. **A test for the upload limit.** ★★☆ Write a test that uploads five `.txt` files for one session ID and checks that each upload gets a 200. Then upload a sixth and check that it gets a 400 with the detail `Too many documents.` Use the fake AI, and pick a fresh session ID (like `"limit-test"`) so this test doesn't collide with uploads from other tests that share the same in-memory `qa` store.

2. **Grow the evaluation set.** ★★☆ Add three questions to `eval_questions.csv` about parts of the guide it doesn't cover yet, like wheelchair access, how long holds are kept, and who Story Time is for. Fill in all five columns, separating alternative phrases with `|` (spaces around `|` are trimmed). Run `s03_evaluate_strict.py`, and then read the three answers yourself. Does the phrase check agree with you?

3. **A test for sources_of().** ★☆☆ `sources_of()` in `qa.py` should list each source once, in order, even if several chunks come from the same section. Write a test that gives it three hits, two from `"Opening Hours"` and one from `"Events"`, and checks that it returns `["Opening Hours", "Events"]`. (Each hit is a `(score, source, text)` tuple, as in `qa.py`, and importing `qa.py` builds the guide's vectors, so put the fake AI in place first.)
