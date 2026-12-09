# Chapter 8: Errors and Modules

Since [Chapter 2](ch02-values-and-variables.md), you've been causing errors on purpose and learning to read them from the last line up. But every error so far has been your own mistake, and fixing the mistake made the error go away.

Some errors aren't yours to fix. You ask for a number, and the user types `twenty`. You send the AI a question, and Ollama isn't running. The model is busy, and the answer is slow to come. These things happen no matter how correct your code is.

If your program dies with red text every time, that's a problem.

First, you'll get a firm handle on reading error messages and on making your program cope when one happens. Then you'll learn `import` properly, so you can use code other people wrote. Then you'll turn your own code into a module that other code can use.

Here's what you'll learn:

- How to read an error message that runs many lines
- How to handle errors with `try`, `except`, `else`, and `finally`
- How `import` works, and a few parts of the standard library (`time`, `datetime`, `random`)
- How to make your own module, and what `if __name__ == "__main__":` does
- How to try again when the AI server is off or slow

The examples for this chapter are in `companion/ch08/ch08.ipynb` and `companion/ch08/library_tools.py`. Run the two **Setup** cells at the top first.

## 8.1 Reading an Error Message {#s8-1}

The errors you've seen so far were a line or two long. In a program where functions call other functions, error messages get longer. Let's split a simplified version of the `days_to_finish` calculation from [Chapter 6](ch06-functions.md) into two functions.

```python
def days_to_finish(total_pages: int, pages_per_day: int) -> int:
    return total_pages // pages_per_day


def reading_plan(title: str, total_pages: int, pages_per_day: int) -> str:
    days = days_to_finish(total_pages, pages_per_day)
    return f"{title}: {days} days"
```

`reading_plan()` calls `days_to_finish()`. What happens if you read 0 pages a day? The next cell is **(error on purpose)**.

```python
print(reading_plan("Dune", 412, 0))
```

```
---------------------------------------------------------------------------
ZeroDivisionError                         Traceback (most recent call last)
Cell In[2], line 1
----> 1 print(reading_plan("Dune", 412, 0))

Cell In[1], line 6, in reading_plan(title, total_pages, pages_per_day)
      5 def reading_plan(title: str, total_pages: int, pages_per_day: int) -> str:
----> 6     days = days_to_finish(total_pages, pages_per_day)
      7     return f"{title}: {days} days"

Cell In[1], line 2, in days_to_finish(total_pages, pages_per_day)
      1 def days_to_finish(total_pages: int, pages_per_day: int) -> int:
----> 2     return total_pages // pages_per_day

ZeroDivisionError: integer division or modulo by zero
```

A long error message like this is called a **traceback**. It shows, step by step, the path the program took before the error happened. Here's the order to read it in:

1. **The last line** tells you what went wrong. `ZeroDivisionError` means you divided by zero.
2. **The last chunk** tells you where it happened: line 2 of `days_to_finish`, at `total_pages // pages_per_day`, where the arrow `---->` points.
3. **Working your way up** tells you who called that code. Line 6 of `reading_plan` called `days_to_finish`, and line 1 of the cell we ran called `reading_plan`.

Where the error happened (`//`) and what caused it (passing in 0) are in different places. Nothing's wrong with the division line. The 0 came from the call at the very top. That's why you read a traceback from the bottom up, following the question "where did this value come from?"

The number in `Cell In[1]` is the order in which the cells were run in the notebook. You may see different numbers on your screen.

> **When you hit an error you don't recognize,** copy the last line exactly and search for it. The error name (`ZeroDivisionError`) and its message are the same for programmers all over the world. Almost always, someone has already written about running into the same thing.

## 8.2 try, except, else, and finally {#s8-2}

In [Chapter 2](ch02-values-and-variables.md), we said that typing something other than a number into `int(input())` causes a `ValueError`, and that you'd learn to handle it in [Chapter 8](ch08-errors-and-modules.md). This is that moment.

```python
answer = input("Pages per day: ")

try:
    pages_per_day = int(answer)
    print(f"Dune takes {412 // pages_per_day} days.")
except ValueError:
    print(f"'{answer}' isn't a whole number.")
```

Type `twenty`, and you'll see this:

```
Pages per day: twenty
'twenty' isn't a whole number.
```

Instead of a red error, you get a helpful message.

- Python tries running the code in the `try:` block.
- If a `ValueError` happens along the way, the program doesn't stop. It jumps to the `except ValueError:` block instead. The rest of the `try` block (the `print`) doesn't run.
- If no error happens, the `except` block is skipped.

After `except`, you write the name of the error you want to handle. You find that name on the last line of the traceback. The reading skills from [Section 8.1](ch08-errors-and-modules.md#s8-1) pay off here. If you also want to inspect or print the error's message, add `as error` (like `except ValueError as error:`)—you'll use that in [Section 8.5](ch08-errors-and-modules.md#s8-5).

Dealing with errors like this is called **exception handling**. In Python, an error that happens while a program is running is called an **exception**.

### Several Errors, Plus else and finally

```python
def safe_plan(total_pages: int, answer: str) -> str:
    try:
        pages_per_day = int(answer)
        days = total_pages // pages_per_day
    except ValueError:
        return "Please type a whole number."
    except ZeroDivisionError:
        return "You need to read at least one page a day."
    else:
        return f"{days} days"
    finally:
        print(f"(checked '{answer}')")


print(safe_plan(412, "25"))
print(safe_plan(412, "twenty"))
print(safe_plan(412, "0"))
```

```
(checked '25')
16 days
(checked 'twenty')
Please type a whole number.
(checked '0')
You need to read at least one page a day.
```

- You can have more than one `except`. Here, each kind of error gets its own message.
- The `else:` block runs only if nothing went wrong in `try`.
- The `finally:` block always runs, error or no error. It even runs right before the function finishes with `return`. So `(checked ...)` prints before each result. This is the place for things that must happen no matter what, like cleaning up a file or a connection.

Use `else` and `finally` only when you need them. Most of the time, `try` and `except` are all you need.

### Asking Again Until the Input Is Right

Combine this with `while True` and `break` from [Chapter 4](ch04-lists-and-loops.md), and you can keep asking until the user types something valid.

```python
while True:
    answer = input("Pages per day: ")
    try:
        pages_per_day = int(answer)
        break
    except ValueError:
        print("Please type a whole number, like 25.")

print("Got it:", pages_per_day)
```

```
Pages per day: lots
Please type a whole number, like 25.
Pages per day: 25
Got it: 25
```

If `int()` works, the `break` on the next line ends the loop. If it fails, Python jumps to `except` before it reaches `break`, prints the message, and the loop starts over. You'll see this pattern a lot when programs take input from users.

> **Don't catch every error.** If you write `except:` with no error name, it catches every error. That can look convenient, but it also quietly hides mistakes you need to fix, like typos. Catch only the errors you know how to handle, by name.

## 8.3 import and the Standard Library {#s8-3}

In [Chapter 7](ch07-strings-and-files.md), you got a preview of `import csv` and `import json`. Python comes with hundreds of bundles of code like these that you can bring in and use right away. Together, they're called the **standard library**. Let's look at three you'll use often.

### time: Measuring Time and Waiting

```python
import time

start = time.time()
time.sleep(1.5)
print(f"That took {time.time() - start:.1f} seconds.")
```

```
That took 1.5 seconds.
```

Once you bring in the `time` module with `import time`, you can use the features that start with `time.`. `time.time()` gives you the current time as a number of seconds, and `time.sleep(1.5)` waits for 1.5 seconds. Subtracting the start time from the end time tells you how long it took.

The `{...:.1f}` in the f-string means "show one digit after the decimal point." You can set how a value is displayed by putting a colon and a format inside the curly braces like this.

### datetime: Working with Dates

The Willow Creek Library lends items for 21 days. If you borrow a book today, when is it due?

```python
from datetime import date, timedelta

today = date.today()
due = today + timedelta(days=21)
print("Borrowed:", today)
print("Due:", due)
print("Due on a", due.strftime("%A"))
```

```
Borrowed: 2026-11-25
Due: 2026-12-16
Due on a Wednesday
```

When you run it, you'll see dates based on the day you run it.

- `from datetime import date, timedelta` brings in only two things from the `datetime` module, `date` and `timedelta`. Brought in this way, you can use them by name, without putting `datetime.` in front.
- `date.today()` is today's date.
- `timedelta(days=21)` is "a span of 21 days." Add it to a date, and you get the date 21 days later. It works out the change of month for you.
- `strftime("%A")` turns a date into the name of its day of the week.

### random: Picking at Random

```python
import random

picks = ["Dune", "Matilda", "Kindred", "Holes"]
print("Today's staff pick:", random.choice(picks))
```

```
Today's staff pick: Holes
```

`random.choice()` picks one item from a list at random. You may get a different book each time you run it.

### Bringing Something In Under a Different Name

```python
import datetime as dt

print(dt.date(2026, 12, 25) - dt.date(2026, 11, 25))
```

```
30 days, 0:00:00
```

`import datetime as dt` brings in the `datetime` module under the shorter name `dt`. Subtracting one date from another gives you a `timedelta`, and printing it shows the span of time.

### The Standard Library vs. Libraries You Install

The `openai` library you installed with `%pip install openai` in [Chapter 1](ch01-running-ai-on-your-computer.md) isn't part of the standard library. Other people built it and shared it, so you have to install it separately. Once it's installed, you `import` it the same way. The only difference is that the standard library is there to `import` without installing anything. [Chapter 10](ch10-from-notebook-to-project.md) has more about libraries you install.

## 8.4 Making Your Own Module {#s8-4}

What if you want to use `days_to_finish()` and `is_late()` from [Chapter 6](ch06-functions.md) in another notebook? Instead of copying them every time, put the functions in a `.py` file and `import` them. A `.py` file you can `import` is called a **module**. `time` and `csv` are modules someone else wrote.

Open `companion/ch08/library_tools.py` in VS Code. It isn't a notebook. It's a file with only code in it.

```{.python filename="library_tools.py"}
"""Small helpers for Willow Creek Library."""

LOAN_DAYS = 21


def days_to_finish(total_pages: int, pages_per_day: int = 25) -> int:
    days = total_pages // pages_per_day
    if total_pages % pages_per_day > 0:
        days += 1
    return days


def is_late(days_borrowed: int) -> bool:
    return days_borrowed > LOAN_DAYS


print("library_tools is loaded. Its name is:", __name__)
```

The sentence at the top, wrapped in three double quotes, is a note that says what this module is. A note like this is called a **docstring**, and it's what `help()` shows when you look up a module or function. A name in capitals, like `LOAN_DAYS`, signals a value that doesn't change, as you saw in [Section 2.3](ch02-values-and-variables.md#s2-3). We'll get to the `__name__` on the `print` line above in a moment. For now, go back to the notebook and use the module.

```python
from library_tools import days_to_finish, is_late

print(days_to_finish(500, 20))
print(is_late(10))
```

```
library_tools is loaded. Its name is: library_tools
25
False
```

The module's name is the file name, `library_tools.py`, without the `.py`. If it's in the same folder as the notebook, you can bring it right in. When you `import` a module, its code runs once, from top to bottom. That's why the `print()` at the bottom of the code shown above ran on import. (You'll see the rest of `library_tools.py` right below.)

### Only When You Run It Directly: `if __name__ == "__main__":`

There's also this code at the bottom of the module file:

```{.python filename="library_tools.py"}
if __name__ == "__main__":
    print("Testing library_tools...")
    print(days_to_finish(432), "should be 18")
    print(is_late(25), "should be True")
```

This part didn't run when you imported the module into the notebook. This time, let's run `library_tools.py` directly. With the file open in VS Code, click the **Run Python File** button (the triangle) in the top-right corner of the editor. The result shows up in the terminal below.

```
library_tools is loaded. Its name is: __main__
Testing library_tools...
18 should be 18
True should be True
```

This time, the test code ran too. The difference is in `__name__`.

- When some other code imports the file, `__name__` holds the module's name, `"library_tools"`.
- When you run the file directly, `__name__` holds `"__main__"`.

So the `if __name__ == "__main__":` block runs only when you run the file directly. The person who writes a module can put code there to check that the functions work, and it won't get in the way when someone else imports the module.

From [Chapter 10](ch10-from-notebook-to-project.md) on, you'll build programs in `.py` files instead of notebooks. Every one of those files ends with this pattern. You'll review it in [Chapter 10](ch10-from-notebook-to-project.md), when you run a file from the terminal.

> **If you changed a module and the notebook doesn't see the change,** restart the notebook's kernel (the **Restart** button at the top of the notebook). Once Python has imported a module, it remembers it and doesn't read it again.

## 8.5 AI Practice: When Ollama Is Off or Slow {#s8-5}

In "When Something Goes Wrong" in [Chapter 1](ch01-running-ai-on-your-computer.md), the setup check cell told you "Can't reach Ollama" when Ollama wasn't running. That cell had a `try` and an `except APIConnectionError` in it all along. Now you can read that code.

This time, let's go a step further. We'll write a function that waits a moment and tries again when it can't connect. Maybe you started the Ollama app a second ago and it isn't quite ready for requests yet, or maybe it couldn't answer for a moment.

First, define `ask_ai()` from [Chapter 6](ch06-functions.md) again, with two changes:

```python
import time

from openai import OpenAI, APIConnectionError

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY, max_retries=0)


def ask_ai(prompt: str, system: str | None = None) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        instructions=system,
        reasoning={"effort": "none"},
    )
    return response.output_text
```

- We also bring in `APIConnectionError`. It's the exception the `openai` library raises when it can't connect to the AI server.
- We added `max_retries=0` when making the client. The `openai` library actually tries two more times on its own when a connection fails. We turned that off so you can see how retrying works by writing it yourself.

Before the code, here's the plan in plain words:

1. Try to ask the AI.
2. If it works, hand back the answer and stop.
3. If the connection fails, print what went wrong.
4. If that was the last allowed attempt, give up and pass the error along.
5. Otherwise, wait a little, then go back to step 1. Wait twice as long each time.

Each step in the plan matches a line below. Read the code with the plan beside it.

Now here's the function that tries again:

```python
def ask_ai_with_retry(
    prompt: str,
    system: str | None = None,
    attempts: int = 3,
    wait: float = 2.0,
) -> str:
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    for attempt in range(1, attempts + 1):
        try:
            return ask_ai(prompt, system=system)
        except APIConnectionError as error:
            print(f"Attempt {attempt} failed: {error}")
            if attempt == attempts:
                raise
            print(f"Waiting {wait}s before trying again...")
            time.sleep(wait)
            wait *= 2
```

```mermaid
flowchart TD
    s(["ask_ai_with_retry()"]) --> a["try ask_ai()"]
    a -- "answer" --> ok(["return the answer"])
    a -- "APIConnectionError" --> last{"last attempt?"}
    last -- "yes" --> fail(["raise the error"])
    last -- "no" --> w["time.sleep(wait)<br/>wait *= 2"]
    w --> a
```
*Figure 8-1: How retrying works. After a failure, the function waits and tries again, doubling the wait each time. If the last attempt fails too, it passes the error along.*

- `if attempts < 1: raise ValueError(...)` guards against nonsensical input (zero or negative attempts) by raising an error on purpose with a message.
- `for attempt in range(1, attempts + 1):` makes up to three attempts.
- If an attempt works, `return` sends back the answer and the function ends right there, loop and all.
- The `as error` in `except APIConnectionError as error:` catches the exception under the name `error`, so you can print what went wrong.
- If that was the last attempt, `raise` raises the exception again. That tells whoever called the function, "It didn't work in the end." It's important not to hide a failure quietly.
- Otherwise, `time.sleep(wait)` waits, and the next wait is twice as long. When a server is busy, firing off request after request without a break only makes it busier. Waiting a little longer each time is the polite thing to do.

If Ollama is running, the first attempt works:

```python
print(ask_ai_with_retry("What is a library? Answer in one sentence."))
```

```
A library is an institution or facility that collects, organizes, and preserves books, media, and other resources to provide access for research, learning, and leisure.
```

### If Ollama Is Off

You can try this without turning Ollama off. As a quick notebook test trick, swap in a client pointing to an unused address, then restore the real one in `finally`. (In larger projects, you pass the client as a parameter instead, as in [Chapter 10](ch10-from-notebook-to-project.md).)

```python
real_client = client
wrong_url = "http://localhost:11999/v1/"  # nothing is listening here
client = OpenAI(base_url=wrong_url, api_key="x", max_retries=0)

try:
    print(ask_ai_with_retry("Hello?", attempts=3, wait=1))
except APIConnectionError:
    print("Ollama still isn't answering. Is the Ollama app running?")
finally:
    client = real_client
```

```
Attempt 1 failed: Connection error.
Waiting 1s before trying again...
Attempt 2 failed: Connection error.
Waiting 2s before trying again...
Attempt 3 failed: Connection error.
Ollama still isn't answering. Is the Ollama app running?
```

It tried three times, waiting 1 second and then 2 seconds. Then the function passed the exception along with `raise`, and the outer `try` caught it and printed a message. The `finally` block puts the original client back no matter what happens—even if you interrupt the cell partway through. If you really quit the Ollama app and call `ask_ai_with_retry()` with the real client, you'll get the same result.

### If the Answer Takes Too Long

Sometimes the connection works, but no answer comes back. When you make the client, you can set how long to wait with `timeout`. Let's set it to a very short 0.05 seconds on purpose.

```python
impatient = OpenAI(
    base_url=AI_BASE_URL, api_key=AI_API_KEY, timeout=0.05, max_retries=0
)

try:
    impatient.responses.create(
        model=AI_MODEL,
        input="Write a short poem about libraries.",
        reasoning={"effort": "none"},
    )
except APIConnectionError as error:
    print(type(error).__name__, "-", error)
else:
    print("Finished in time! Try an even smaller timeout.")
```

```
APITimeoutError - Request timed out.
```

There's no way to finish a poem in 0.05 seconds, so you get an `APITimeoutError`. (`type(error).__name__` gives the error type's name as a plain string.) This exception is a kind of `APIConnectionError`, so `except APIConnectionError` catches it too. That means our `ask_ai_with_retry()` tries again not only when the server is off, but also when it's too slow.

If you don't set `timeout`, the `openai` library waits up to 600 seconds (10 minutes) for an answer. When you're running a small model on a laptop, a generous limit like that is the better choice. Set it too short, and you'll cut off answers that are still on their way.

> **What if you get the model name wrong?** If there's a typo in `AI_MODEL` in the Setup cells, you'll get a `NotFoundError` with the message `model '...' not found`. That isn't a connection problem, so trying again won't help. That's why our function catches only `APIConnectionError` and lets this error show. Retry only the errors that retrying can fix.

## Summary

- Read a traceback starting from the last line (what went wrong), then work from the bottom up to find where the value came from.
- When an error happens in `try`, Python jumps to the `except` with the matching name. `else` runs when there's no error, and `finally` always runs. Catch only the errors you can handle, by name.
- `import` brings in a module. The standard library (`time`, `datetime`, `random`, and more) works without installing anything.
- Any `.py` file is a module. The `if __name__ == "__main__":` block runs only when you run the file directly.
- The `openai` library raises `APIConnectionError` when it can't connect, and `APITimeoutError`, a kind of `APIConnectionError`, when an answer takes too long. Try again with longer and longer waits, and if it still fails in the end, say so with `raise`.

## Exercises

1. **An ask_int() function.** ★★☆ Write a function that takes a question and keeps asking until the user types a whole number. If the number is smaller than a minimum (1 by default), ask again. Try using `try`, `except`, and `else` from [Section 8.2](ch08-errors-and-modules.md#s8-2).

2. **Working out the due date.** ★★☆ Write `due_date()`, which takes the date an item was borrowed and returns its due date (21 days later), and `days_left()`, which takes a due date and today's date and returns how many days are left. A negative number of days means the item is overdue. (Hint: put `.days` after the span you get by subtracting two dates, and you get the number of days as an integer.)

3. **How long does the AI take?** ★★☆ Loop over a few questions, and use `time.time()` to measure how long each answer takes. Print each time with one digit after the decimal point. Add exception handling so that a failed connection prints a message. Compare the time for a question that asks for a one-sentence answer with one that asks for five sentences. (Leave out questions with no length limit. They can take minutes.)
