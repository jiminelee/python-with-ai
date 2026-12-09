# Chapter 7: Strings and Files

[Chapter 3](ch03-making-decisions.md) left a problem unsolved. If you typed the mode with a capital letter, as in `Summarize`, the program didn't understand it. Real people type in capitals, and they put stray spaces before and after what they type.

There's another problem, too. The conversation history you built in [Chapter 5](ch05-dictionaries-and-data-structures.md) disappears when you close the notebook. The summaries the AI writes for you sit under a cell and then vanish. You need to be able to save results to a file and load them again later.

You'll solve both problems in this chapter. You'll learn string methods for cleaning up text and how to read and write files, and you'll work with the Willow Creek Library's guide for visitors for the first time. It's the very guide that Library Q&A will search in [Chapter 17](ch17-final-project.md).

Here's what you'll learn:

- How to clean up strings with `strip`, `lower`, `split`, `join`, and `replace`
- How to read and write files with `with open(...)`
- How UTF-8 handles letters beyond English, and emoji
- How to read CSV files and read and write JSON files
- How to save the AI's summaries and your conversations to files

The examples for this chapter are in `companion/ch07/ch07.ipynb`, and the files they read are in the `companion/ch07/data/` folder. Run the two **Setup** cells at the top first.

## 7.1 String Methods {#s7-1}

In [Chapter 4](ch04-lists-and-loops.md), you learned about methods, the functions that belong to a list. Strings have plenty of methods too. Let's start with the ones you'll use most for cleaning up input.

```python
answer = "  Summarize "
print(f"[{answer}]")
print(f"[{answer.strip()}]")
print(f"[{answer.strip().lower()}]")
```

```
[  Summarize ]
[Summarize]
[summarize]
```

The square brackets in the f-strings are there so you can see where each string starts and ends.

- `strip()` gives you a new string with the spaces at the start and end removed.
- `lower()` gives you a new string in all lowercase. There's also `upper()`, which does the opposite and makes everything uppercase.

As the third line shows, you can call methods one after another. Here, `lower()` is called on the string that `strip()` returned. This is called **method chaining**.

Remember that string methods don't change the original string. They hand you a new one. That's different from list methods like `sort()` in [Chapter 4](ch04-lists-and-loops.md), which change the list itself. So to use the result, store it in a variable or use it right away.

### Fixing the Problem from Chapter 3

Now you can fix the uppercase problem from [Chapter 3](ch03-making-decisions.md). Clean up the input as soon as you get it:

```python
mode = input("Mode (summarize, explain, or translate): ").strip().lower()

if mode == "summarize":
    print("OK, I'll summarize.")
else:
    print(f"Mode: {mode}")
```

When we tested this, we typed `  Summarize `, with a capital S and spaces before and after it:

```
Mode (summarize, explain, or translate):   Summarize 
OK, I'll summarize.
```

We tacked `.strip().lower()` right onto the string `input()` returned. However you type it, it becomes `"summarize"` and matches the condition. Get in the habit of cleaning up user input like this whenever you take it in.

### Splitting and Joining

```python
tags = "mystery, classic, book club"
tag_list = tags.split(", ")
print(tag_list)

print(" / ".join(tag_list))
```

```
['mystery', 'classic', 'book club']
mystery / classic / book club
```

- `split()` cuts a string apart wherever it finds the text you give it, and returns a list. Here, we cut it at `", "` (a comma and a space). Call `split()` with nothing inside the parentheses, and it splits on spaces and newlines—handy for breaking text into words.
- `join()` goes the other way and combines a list into a single string. The odd part is that you call it on the text you want between the pieces. Read `" / ".join(tag_list)` as "join these with `" / "`."

### Replacing

```python
notice = "The library is closed on Sunday."
print(notice.replace("Sunday", "Sundays and January 1"))
print(notice)
```

```
The library is closed on Sundays and January 1.
The library is closed on Sunday.
```

`replace()` gives you a new string with the part it found swapped out. The second line shows that the original string hasn't changed.

## 7.2 Reading and Writing Files {#s7-2}

### Writing to a File

```python
with open("welcome.txt", "w", encoding="utf-8") as file:
    file.write("Welcome to Willow Creek Library!\n")
    file.write("Ask us anything at the help desk.\n")
```

Run this cell, and a file called `welcome.txt` appears in the same folder as the notebook. Check for it in VS Code's Explorer.

Let's go through it a line at a time:

- `open("welcome.txt", "w", encoding="utf-8")` opens the file. `"w"` is write mode. If the file doesn't exist, it's created. If it does exist, its contents are erased and written over. [Section 7.3](ch07-strings-and-files.md#s7-3) explains `encoding="utf-8"`.
- `with ... as file:` calls the open file `file`, and closes it for you when the indented block ends. A file needs to be closed when you're done with it, or its contents may not get saved properly. `with` takes care of that.
- `file.write()` writes a string to the file. Unlike `print()`, it doesn't start a new line on its own, so we put `\n` at the end of each line ourselves. It's the newline character from [Chapter 6](ch06-functions.md).

### Reading a File

```python
with open("welcome.txt", encoding="utf-8") as file:
    text = file.read()

print(text)
```

```
Welcome to Willow Creek Library!
Ask us anything at the help desk.

```

If you don't give a mode, the file opens in read mode. `read()` returns the whole file as one string. The blank line at the end comes from the `\n` at the end of the file plus the new line that `print()` adds.

Now let's read the library's guide. `data/borrowing.txt` is the "Borrowing and Renewals" part of the Willow Creek Library's guide for visitors.

```python
with open("data/borrowing.txt", encoding="utf-8") as file:
    lines = file.read().splitlines()

print(len(lines), "lines")
for line in lines[:3]:
    print(f"> {line}")
```

```
11 lines
> Borrowing and Renewals
> 
> Most items can be borrowed for 21 days. You can borrow up to 10 items at a time.
```

Put a folder name and `/` in front, as in `"data/borrowing.txt"`, and you open a file inside that folder. In Python code, use `/` on Windows too. `splitlines()` cuts a string into lines and returns a list. We used slicing from [Chapter 4](ch04-lists-and-loops.md) to print only the first three lines.

### Adding to the End

```python
with open("welcome.txt", "a", encoding="utf-8") as file:
    file.write("Free Wi-Fi: WillowCreek-Guest\n")

with open("welcome.txt", encoding="utf-8") as file:
    print(file.read())
```

```
Welcome to Willow Creek Library!
Ask us anything at the help desk.
Free Wi-Fi: WillowCreek-Guest

```

`"a"` is append mode. It keeps what's already there and adds to the end. You use it when you're building up a record over time. Be careful not to mix up `"w"` and `"a"`. One wrong letter can wipe out a record you care about.

### Opening a File That Isn't There

The next cell is **(error on purpose)**.

```python
with open("data/hours.txt", encoding="utf-8") as file:
    print(file.read())
```

```
FileNotFoundError: [Errno 2] No such file or directory: 'data/hours.txt'
```

`FileNotFoundError` means "there's no such file or folder." First check the file name for typos, and then check which folder the notebook is running in. A notebook looks for files starting from the folder the notebook file is in.

## 7.3 UTF-8: Letters Beyond English {#s7-3}

The Willow Creek Library has books in many languages.

Computers store letters as numbers. The set of rules for which letter becomes which number is called an **encoding**. **UTF-8** is the standard encoding that can handle almost every letter in the world, plus emoji.

```python
titles = ["Les Misérables", "Cien años de soledad", "Matilda 📚"]

with open("titles.txt", "w", encoding="utf-8") as file:
    for title in titles:
        file.write(title + "\n")

with open("titles.txt", encoding="utf-8") as file:
    print(file.read())
```

```
Les Misérables
Cien años de soledad
Matilda 📚

```

The é, the ñ, and the emoji were all saved and read back correctly.

That's why every `open()` in this chapter includes `encoding="utf-8"`. Up through Python 3.14, leaving out `encoding` meant Python followed your operating system's setting, and on Windows that often wasn't UTF-8. When that happened, accented letters and emoji came out garbled, or you got an error.

Starting with Python 3.15, UTF-8 is the default on every operating system. Even so, the Python documentation recommends always giving the `encoding` argument so your code works the same on any version. Someone may run your code with a different version of Python, so whenever you open a text file, write `encoding="utf-8"`.

## 7.4 CSV and JSON Files {#s7-4}

### Bringing In Code Someone Else Wrote: import

Python already comes with code for working with CSV and JSON files. You bring that code in when you need it, with `import`. The `from openai import OpenAI` you've been using since [Chapter 1](ch01-running-ai-on-your-computer.md) does the same kind of thing. Once you write `import csv`, you can use the features that start with `csv.`. You'll learn more about `import` in [Chapter 8](ch08-errors-and-modules.md).

### CSV Files

**CSV** (comma-separated values) is a text file that stores a table, with commas between the columns. Spreadsheet programs can save and open CSV files, so they're a popular way to pass data around. Here's what's in `data/loans.csv`:

```
title,member,days_borrowed
Dune,Sam Lee,10
Les Misérables,Priya Shah,25
Cien años de soledad,José García,40
Matilda,Sam Lee,21
Kindred,Amara Okafor,37
```

The first line holds the column names. Each line after that is one loan.

```python
import csv

with open("data/loans.csv", encoding="utf-8", newline="") as file:
    loans = list(csv.DictReader(file))

print(loans[0])
for loan in loans:
    print(loan["title"], loan["days_borrowed"])
```

```
{'title': 'Dune', 'member': 'Sam Lee', 'days_borrowed': '10'}
Dune 10
Les Misérables 25
Cien años de soledad 40
Matilda 21
Kindred 37
```

`csv.DictReader` turns each line into a dictionary, using the column names as keys. Wrapping it in `list()` gives you a list of dictionaries, like the ones in [Chapter 5](ch05-dictionaries-and-data-structures.md). When you open a CSV file, the `csv` documentation recommends adding `newline=""`, as we did here.

In the first line of output, notice the quotation marks in `'days_borrowed': '10'`. Every value you read from a CSV file is a string, the same as with `input()` in [Chapter 2](ch02-values-and-variables.md). To do math with it, you have to convert it with `int()`.

The Willow Creek Library doesn't charge late fees. Instead, if you have an item that's more than 14 days overdue, you can't borrow anything new. Let's use that rule to make a list of overdue loans.

```python
loan_days = 21

for loan in loans:
    days_late = int(loan["days_borrowed"]) - loan_days
    if days_late > 14:
        print(f"{loan['member']}: {loan['title']} ({days_late} days late)")
        print("  Can't borrow anything new until it's returned.")
    elif days_late > 0:
        print(f"{loan['member']}: {loan['title']} ({days_late} days late)")
```

```
Priya Shah: Les Misérables (4 days late)
José García: Cien años de soledad (19 days late)
  Can't borrow anything new until it's returned.
Amara Okafor: Kindred (16 days late)
  Can't borrow anything new until it's returned.
```

The `if` and `elif` from [Chapter 3](ch03-making-decisions.md), the `for` loop from [Chapter 4](ch04-lists-and-loops.md), and the dictionaries from [Chapter 5](ch05-dictionaries-and-data-structures.md) are all working together in one cell.

### JSON

In [Chapter 5](ch05-dictionaries-and-data-structures.md), we said that dictionaries and lists nested inside each other look almost exactly like **JSON**. The `json` library lets you go back and forth between the two.

```python
import json

event = {"name": "Book Club", "day": "Thursday", "time": "18:30"}
text = json.dumps(event)
print(text)
print(type(text))

back = json.loads(text)
print(back["name"])
```

```
{"name": "Book Club", "day": "Thursday", "time": "18:30"}
<class 'str'>
Book Club
```

- `json.dumps()` turns a dictionary or list into a JSON string. The output looks like Python data, but its type is `str`. And in JSON, the quotation marks are always double quotes.
- `json.loads()` goes the other way and turns a JSON string back into a dictionary or list.

The `s` at the end of these names stands for "string." To write to a file or read from one directly, use the versions without the `s`, `json.dump()` and `json.load()`.

```python
events = [
    {"name": "Story Time", "day": "Wednesday", "time": "10:30"},
    {"name": "Book Club", "day": "Thursday", "time": "18:30"},
    {"name": "Teen Code Club", "day": "Saturday", "time": "14:00"},
]

with open("events.json", "w", encoding="utf-8") as file:
    json.dump(events, file, indent=2)

with open("events.json", encoding="utf-8") as file:
    loaded = json.load(file)
print(loaded[2]["name"])
```

```
Teen Code Club
```

`indent=2` says to save it so people can read it comfortably, with line breaks and two spaces of indentation. Open `events.json` in VS Code, and you'll find the event list from [Chapter 5](ch05-dictionaries-and-data-structures.md). The `loaded` list you read back works exactly like the original.

## 7.5 AI Practice: Summarize a File, Save a Chat {#s7-5}

First, define the `ask_ai()` function from [Chapter 6](ch06-functions.md) again. From this chapter on, we'll use it whenever we send a single prompt to the AI. (Later in this section, when we send a list of chat messages instead of a single string, we'll call `client.responses.create()` directly.)

```python
from openai import OpenAI

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)


def ask_ai(prompt: str, system: str | None = None) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        instructions=system,
        reasoning={"effort": "none"},
    )
    return response.output_text
```

### Summarizing the Guide

```python
with open("data/borrowing.txt", encoding="utf-8") as file:
    guide = file.read()

system = "Use plain text. Only use facts from the text."
prompt = "Summarize this in three short bullet points:\n\n" + guide
summary = ask_ai(prompt, system)
print(summary)

with open("borrowing_summary.txt", "w", encoding="utf-8") as file:
    file.write(summary)
```

```
- Most items have a 21-day loan period with up to two online renewals allowed unless someone else has placed a hold on them.
- There are no late fees, but returning overdue items before the 14-day mark is required to borrow new materials.
- E-books and audiobooks can be borrowed through the library app with a limit of five items per borrower.
```

We read the guide from the file, attached it to the prompt, sent it off, and saved the summary we got back to `borrowing_summary.txt`. The `\n\n` in the prompt puts a blank line between the instruction and the guide, so the AI can tell where the guide starts.

Compare the summary with the guide. Every point is about a rule in the guide: the 21-day loan, the two renewals, no late fees, and the five e-books. In [Chapter 4](ch04-lists-and-loops.md), the AI didn't know our library, so it answered with generalities. This time, it read our guide and answered from that, because the system prompt said to use only facts from the text, and we sent the text along with it.

Still, read the second point closely. The guide says you can't borrow anything new while an item is more than 14 days overdue. The summary turned that into "returning overdue items before the 14-day mark is required," which isn't quite the same rule. Even with the right document in hand, a small model can garble what it read. A summary saves you time, but it doesn't replace the original.

Handing the AI the document it needs along with your question is the core idea behind RAG (retrieval-augmented generation) in [Chapter 15](ch15-embeddings-and-rag.md). There, the guide comes in several parts, so you'll learn how to pick out the part that fits the question and hand over only that.

### Saving a Conversation and Picking It Back Up

The message list from [Chapter 5](ch05-dictionaries-and-data-structures.md) is a list of dictionaries, so you can save it as a JSON file.

```python
question = "Name one novel set in Colombia. "
question += "Reply with only the title and author."
messages = [{"role": "user", "content": question}]

response = client.responses.create(
    model=AI_MODEL, input=messages, reasoning={"effort": "none"}
)
messages.append({"role": "assistant", "content": response.output_text})
print(response.output_text)

with open("chat_history.json", "w", encoding="utf-8") as file:
    json.dump(messages, file, ensure_ascii=False, indent=2)
print("Saved", len(messages), "messages.")
```

```
Cien años de soledad by Gabriel García Márquez
Saved 2 messages.
```

Notice that the prompt sets the format: reply with only the title and author. When we first built this example, we asked only "Recommend a novel set in Colombia." The model made up a book that doesn't exist. Then it kept correcting itself ("Wait, to clarify...") over and over, and went on writing for minutes without stopping.

With a small model, it pays to say how long the answer should be and what shape it should take. You'll learn more tricks like this in [Chapter 13](ch13-prompts-and-conversations.md).

We added `ensure_ascii=False` to `json.dump()`. Without it, letters like é and ñ are saved as hard-to-read codes like `\u00f1`. (They turn back into ñ when you load the file, so nothing is lost, but the file is hard for a person to read.) With it, you see the letters as they are when you open `chat_history.json`.

Now suppose you closed the notebook and opened it again. (If you actually do that, re-run the Setup cells, the `json` import cell in [Section 7.4](ch07-strings-and-files.md#s7-4), and the `client` cell in [Section 7.5](ch07-strings-and-files.md#s7-5) first.) Load the saved conversation, and you can pick up where you left off.

```python
with open("chat_history.json", encoding="utf-8") as file:
    messages = json.load(file)

messages.append({"role": "user", "content": "Who wrote it?"})
response = client.responses.create(
    model=AI_MODEL, input=messages, reasoning={"effort": "none"}
)
print(response.output_text)
```

```
Gabriel García Márquez
```

The AI knew that "it" in "Who wrote it?" meant the novel it had named. That's because we sent the message list we loaded from the file. The memory of the conversation lives in a file now, so closing the notebook doesn't erase it.

## Summary

- The string methods `strip()`, `lower()`, `split()`, `join()`, and `replace()` don't change the original string. They return a new one. Get in the habit of cleaning up input with `.strip().lower()`.
- Open a file with `with open(filename, mode, encoding="utf-8") as file:`. `"w"` writes a new file, `"a"` adds to the end, and leaving out the mode means read.
- UTF-8 is an encoding that handles almost every letter, plus emoji. It's the default starting with Python 3.15, but always write `encoding="utf-8"` anyway.
- `import csv` and `import json` bring in features that come with Python. Values read from a CSV file are strings, and JSON goes straight to and from dictionaries and lists.
- Hand the AI a document along with your question, and it answers from that document. Save a conversation as JSON, and you can pick it up again later.
- Tell a small model how long its answer should be and what format to use. An open-ended question can lead to an answer that never ends.

## Exercises

1. **Clean up the genre tags.** ★★☆ The genre tags members typed in are a mess: `" Mystery,classic , MYSTERY,  Fantasy ,classic"`. Split them at the commas, remove the spaces at the start and end, make them lowercase, and print them in alphabetical order with no repeats. (Hint: try a list comprehension from [Chapter 4](ch04-lists-and-loops.md) together with `set()` from [Chapter 5](ch05-dictionaries-and-data-structures.md).)

2. **A reading log.** ★★☆ Ask for a book title and the number of pages read today, and add a line to `reading_log.csv` in the form `title,pages` (with no header row). Then read the whole file and print the total number of pages read so far. Run the cell a few times and check that the log keeps growing. (Hint: open the file in `"a"` mode to add a line, and read it back with `splitlines()` and `split(",")`. There's no header row, so `csv.DictReader` doesn't fit here.)

3. **Friendly overdue reminders.** ★★★ For each loan in `data/loans.csv` that's past 21 days, use `ask_ai()` to write one friendly reminder sentence, and save each one as a line in `reminders.txt`. Put the fact that the Willow Creek Library charges no late fees in the system prompt, so the AI doesn't make up anything about fees.
