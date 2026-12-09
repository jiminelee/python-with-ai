# Chapter 5: Dictionaries and Data Structures

Let's write down what we know about Sam, a member of the Willow Creek Library. Their full name is Sam Lee, their library card number is WC-1042, and they have 3 books checked out right now with no holds. Put that in a list from [Chapter 4](ch04-lists-and-loops.md), and you get `["Sam Lee", "WC-1042", 3, False]`.

But looking at that list, can you tell what the 3 means? It could be the number of books checked out, the number of days overdue, or the floor Sam lives on. It would help if each value had a label.

A dictionary is a type that stores each value under a name. Once you've learned dictionaries, you'll combine them with lists to hold more complicated information, like the library's events. At the end of the chapter, you'll use a dictionary to solve the problem [Chapter 4](ch04-lists-and-loops.md) left open: the AI couldn't remember what you'd said earlier.

Here's what you'll learn:

- How to store information in a dictionary as keys and values, and get it back out
- How to loop over a dictionary
- How to put lists and dictionaries inside each other
- What tuples and sets are
- How to keep a conversation going with the AI using a list of messages

The examples for this chapter are in `companion/ch05/ch05.ipynb`. Run the two **Setup** cells at the top first.

## 5.1 Dictionary Basics {#s5-1}

A **dictionary** stores **keys** paired with **values**. You write it as `key: value` pairs separated by commas, inside curly braces `{ }`.

```python
member = {
    "name": "Sam Lee",
    "card_number": "WC-1042",
    "books_out": 3,
    "has_hold": False,
}

print(member["name"])
print(member["books_out"])
```

```
Sam Lee
3
```

Now it's clear what the 3 is. It's the value stored under the key `"books_out"`. To get a value out, you use square brackets the way you did with lists, but you put in a key instead of a position number. It works like a real dictionary: you look up a word (the key) and find its meaning (the value). That's where the name comes from.

Writing a dictionary across several lines makes it easier to read. The comma after the last pair is optional. A lot of people leave it in, because then you can't forget the comma when you add another line later.

### Asking for a Key That Isn't There

The next cell is **(error on purpose)**. It asks for an `"email"` key that we haven't added yet.

```python
print(member["email"])
```

```
KeyError: 'email'
```

`KeyError` means "there's no such key." When you aren't sure a key exists, use the `get()` method:

```python
print(member.get("email"))
print(member.get("email", "no email on file"))
```

```
None
no email on file
```

If the key isn't there, `get()` gives you `None` instead of an error. **None** is a special value that means "no value." If you give `get()` a second value, it hands that back instead when the key is missing. You'll see more of `None` in [Chapter 6](ch06-functions.md).

### Changing and Adding Values

```python
member["books_out"] = 4
member["email"] = "sam@example.com"
print(member)
print("email" in member)
```

```
{'name': 'Sam Lee', 'card_number': 'WC-1042', 'books_out': 4, 'has_hold': False, 'email': 'sam@example.com'}
True
```

Assign a value to a key that's already there, and the value changes. Assign to a key that isn't there, and a new pair gets added. It's a lot like variables in [Chapter 2](ch02-values-and-variables.md). With a dictionary, `in` checks whether a key is there. To remove a key and its value, use `del member["email"]`.

Keys can't repeat within one dictionary. If you assign to the same key again, you don't get a second pair. The value changes instead.

## 5.2 Looping over a Dictionary {#s5-2}

You can loop over a dictionary with `for` too. Loop over the dictionary itself, and you get its keys, one at a time.

```python
for key in member:
    print(key)
```

```
name
card_number
books_out
has_hold
email
```

To get the keys and values together, use the `items()` method. As with `enumerate()` in [Chapter 4](ch04-lists-and-loops.md), you put two names after `for`.

```python
for key, value in member.items():
    print(f"{key}: {value}")
```

```
name: Sam Lee
card_number: WC-1042
books_out: 4
has_hold: False
email: sam@example.com
```

If you need only the keys, there's a `keys()` method, and for only the values, there's `values()`.

### Looking Up Opening Hours

Dictionaries are a great fit for "give me this, and I'll tell you that" jobs. Let's store the Willow Creek Library's opening hours for each day of the week.

```python
hours = {
    "Monday": "9:00-20:00",
    "Tuesday": "9:00-20:00",
    "Wednesday": "9:00-20:00",
    "Thursday": "9:00-20:00",
    "Friday": "9:00-17:00",
    "Saturday": "9:00-17:00",
    "Sunday": "closed",
}

day = input("Which day? ")
print(f"{day}: {hours.get(day, 'Please type a day like Monday.')}")
```

Type `Friday` (with a capital F), and you'll see:

```
Which day? Friday
Friday: 9:00-17:00
```

You could compare the day seven times with the `if` and `elif` from [Chapter 3](ch03-making-decisions.md). With a dictionary, the lookup takes one line. If you type a day that isn't in the dictionary, the second value you gave `get()` becomes the message.

Notice the single quotes inside the f-string. The whole f-string is wrapped in double quotes, so the string inside it uses single quotes. Starting with Python 3.12, double quotes inside work too. But they cause an error in Python 3.11 and earlier, and they make it hard for people to see where each string ends. So get in the habit of using the other kind of quotation mark on the inside.

## 5.3 Dictionaries Inside Lists {#s5-3}

The Willow Creek Library runs three regular events. Each one has a name, a day, a time, and an age group. You can store one event as a dictionary, and several events as a list of those dictionaries.

```python
events = [
    {"name": "Story Time", "day": "Wednesday",
     "time": "10:30", "ages": "2-5"},
    {"name": "Book Club", "day": "Thursday",
     "time": "18:30", "ages": "adults"},
    {"name": "Teen Code Club", "day": "Saturday",
     "time": "14:00", "ages": "13-18"},
]

for event in events:
    print(f"{event['name']}: {event['day']} at {event['time']}")
```

```
Story Time: Wednesday at 10:30
Book Club: Thursday at 18:30
Teen Code Club: Saturday at 14:00
```

The `for` loop from [Chapter 4](ch04-lists-and-loops.md) takes the dictionaries out of the list one at a time and calls each one `event`. Then, as in [Section 5.1](ch05-dictionaries-and-data-structures.md#s5-1), it gets values out by key. A structure like this, with one type inside another, is called a **nested structure**.

Each dictionary is too long for one line, so it's split over two. Inside brackets or braces, you can break lines like this, and Python still reads it as one piece. (Book Club actually meets on the first Thursday of each month, though here we've stored only the day of the week.)

To get a value out of a nested structure, you work your way in from the outside:

```python
print(events[2]["name"])
print(len(events))
```

```
Teen Code Club
3
```

`events[2]` is the third dictionary in the list, and from it we took `["name"]`. Combine this with an if statement, and you can pick out only the events you want:

```python
day = "Saturday"
for event in events:
    if event["day"] == day:
        print(f"On {day}: {event['name']} ({event['ages']})")
```

```
On Saturday: Teen Code Club (13-18)
```

It works the other way around, too. You can put a list inside a dictionary. Let's store a list of books for each genre.

```python
shelves = {
    "mystery": ["Rebecca", "The Big Sleep"],
    "science fiction": ["Dune", "Kindred"],
}
shelves["mystery"].append("Gaudy Night")
print(shelves["mystery"])
```

```
['Rebecca', 'The Big Sleep', 'Gaudy Night']
```

`shelves["mystery"]` is a list, so you can use `append()` from [Chapter 4](ch04-lists-and-loops.md) on it as usual.

### This Shape Has a Name: JSON

The dictionaries and lists you've made so far live in your computer's memory only while the program is running. When the program ends, they're gone. To save that data to a file or send it to another program, you have to write it out as text. And the program on the other end might not be written in Python. So you need a way of writing data that everyone agrees on, one that any programming language can read and write.

The most popular one is **JSON** (JavaScript Object Notation). It has JavaScript in its name because it started out in that language. These days, Python and almost every other language can read and write JSON.

Here's the `events` list from above, written as JSON:

```json
[
  {"name": "Story Time", "day": "Wednesday",
   "time": "10:30", "ages": "2-5"},
  {"name": "Book Club", "day": "Thursday",
   "time": "18:30", "ages": "adults"},
  {"name": "Teen Code Club", "day": "Saturday",
   "time": "14:00", "ages": "13-18"}
]
```

It looks almost exactly like the Python code. Square brackets are lists, and curly braces are dictionaries. Before the colon is the key, and after it is the value.

JSON calls its version of a dictionary an **object**, and its version of a list an **array**. When you run into these words in documentation or error messages, think "dictionary" and "list." The names are different, but the shape and meaning are the same.

There are a few small differences:

| Python | JSON |
|---|---|
| dictionary `{ }` | object `{ }` |
| list `[ ]` | array `[ ]` |
| `'...'` or `"..."` | `"..."` only |
| keys: strings, numbers, and other fixed values | string keys only |
| `True`, `False` | `true`, `false` |
| `None` | `null` |
| trailing comma allowed | no trailing comma |

For example, part of the member information from [Section 5.1](ch05-dictionaries-and-data-structures.md#s5-1) looks like `{"name": "Sam Lee", "has_hold": false}` in JSON. `False` turned into a lowercase `false`. You'll almost never have to fix differences like this by hand. The `json` library you'll meet in [Chapter 7](ch07-strings-and-files.md) converts between Python and JSON for you.

JSON keeps coming back throughout this book:

- The AI call cell you've been using since [Chapter 1](ch01-running-ai-on-your-computer.md) uses JSON. The `openai` library writes your question as JSON and sends it to Ollama, and Ollama sends its answer back as JSON. You don't see it on the screen, but it's there.
- In [Chapter 7](ch07-strings-and-files.md), you'll save and read JSON files.
- In [Chapter 11](ch11-the-internet-and-apis.md), you'll trade JSON with other services on the internet.
- In [Chapter 14](ch14-structured-output.md), you'll ask the AI to give its answers in the shape of JSON.

For now, it's enough to recognize JSON as "dictionaries and lists written out as text." If you can read the nested structures you've learned here, you can read JSON.

## 5.4 A Quick Look at Tuples and Sets {#s5-4}

Python has two more types for grouping values. You'll use them rarely, but one trick with tuples comes back in [Chapter 15](ch15-embeddings-and-rag.md), and you'll meet both in other people's code.

### Tuples: Lists You Can't Change

You make a **tuple** with parentheses `( )`, and like a list, it keeps its values in order. The difference is that once you make a tuple, you can't change it.

```python
location = ("Science Fiction", 7, 3)
print(location[0])

shelf_name, shelf, row = location
print(f"Shelf {shelf}, row {row}")
```

```
Science Fiction
Shelf 7, row 3
```

The line `shelf_name, shelf, row = location` splits the tuple's values into three variables at once. This is called **unpacking**. When you wrote `for number, title in enumerate(...)` in [Chapter 4](ch04-lists-and-loops.md), you were doing the same thing.

Tuples are for values that travel together as a group and shouldn't change, like a shelf location. If you try to assign to one (`location[1] = 8`), Python raises a `TypeError`.

### Sorting a List of Tuples

Python sorts a list of tuples by their first value, and looks at the second only when two first values match.

```python
ratings = [(4.2, "Dune"), (4.8, "Matilda"), (3.9, "Holes")]
for score, title in sorted(ratings, reverse=True):
    print(score, title)
```

```
4.8 Matilda
4.2 Dune
3.9 Holes
```

We stored them as `(score, title)` and sorted with `sorted(..., reverse=True)`, so the highest ratings come first. Keep this trick in mind. In [Chapter 15](ch15-embeddings-and-rag.md), to pick the documents most similar to your question, you'll sort a list of `(similarity, document)` tuples exactly the same way.

### Sets: Collections with No Repeats

A **set** holds each value only once. Turn a list into a set with `set()`, and the repeats disappear.

```python
genres = ["mystery", "fantasy", "mystery", "history", "fantasy"]
unique_genres = set(genres)
print(unique_genres)
print(len(unique_genres))
```

```
{'mystery', 'fantasy', 'history'}
3
```

Five genres became three once the repeats were gone. A set has no order, so the order you see can change from one run to the next. Sets are handy when you want to count how many different kinds of something you have. (An empty `{}` makes a dictionary, so use `set()` for an empty set.)

## 5.5 AI Practice: A Chat That Remembers {#s5-5}

At the end of [Chapter 4](ch04-lists-and-loops.md), the AI couldn't tell what a follow-up question was referring to because we sent each question on its own. Let's fix that now.

If you think about it, a conversation is a list of who said what. Each thing someone says can be a dictionary with a "who" and a "what," and the whole conversation can be a list of those dictionaries. It's the same shape you used for the events in [Section 5.3](ch05-dictionaries-and-data-structures.md#s5-3). One thing the person says looks like `{"role": "user", "content": "What is an e-book?"}`.

- `"role"` is who said it. What the person says is `"user"`, and what the AI says is `"assistant"`.
- `"content"` is what was said.

We didn't make up this format. It comes from OpenAI's API, and Ollama understands it too.

First, connect to the AI. This is the same cell as in [Chapter 4](ch04-lists-and-loops.md).

```python
from openai import OpenAI

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
```

This time, instead of a string, you give `input=` a list of messages.

```python
messages = [
    {"role": "user", "content": "What is an e-book? Answer in one sentence."},
]

response = client.responses.create(
    model=AI_MODEL,
    input=messages,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

```
An e-book is a digital version of a book, typically stored on electronic devices and accessed via software rather than printed paper.
```

With only one message, this is no different from [Chapter 1](ch01-running-ai-on-your-computer.md). The difference shows up with the next question. Add the AI's answer to the list as an `"assistant"` message, add the next question after it, and send the whole list.

```python
messages.append({"role": "assistant", "content": response.output_text})
messages.append({"role": "user", "content": "Who usually makes them?"})

response = client.responses.create(
    model=AI_MODEL,
    input=messages,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

```
E-books are usually made by a combination of authors who create the content, publishers or self-publishing platforms who format and distribute the text, and designers who ensure it functions across different e-readers and devices.
```

The AI understood that "them" in "Who usually makes them?" meant e-books. This time, it got the earlier question and its own answer along with the new question. (If you want to run this cell again, re-run the cell above first so the same turn isn't appended twice.)

Here's something important. The AI doesn't remember anything on its own. It only seems to remember because we send it the whole conversation so far, every single time. The memory isn't in the AI. It's in the `messages` list in our code.

### A Chat Loop That Remembers

Let's put the message list into the chat loop from [Chapter 4](ch04-lists-and-loops.md).

```python
messages = []
print("Ask me anything. Type 'quit' to stop.")

while True:
    question = input("You: ")
    if question == "quit":
        break
    if not question:
        continue
    messages.append({"role": "user", "content": question})
    response = client.responses.create(
        model=AI_MODEL,
        input=messages,
        reasoning={"effort": "none"},
    )
    answer = response.output_text
    messages.append({"role": "assistant", "content": answer})
    print("AI:", answer)

print(f"Bye! We exchanged {len(messages)} messages.")
```

```
Ask me anything. Type 'quit' to stop.
You: What is an e-book? Answer in one sentence.
AI: An e-book (electronic book) is a digital version of a traditional book that can be read on various electronic devices such as tablets, e-readers, and computers instead of paper.
You: Who usually makes them?
AI: E-books are typically made by publishers, who can be traditional publishing houses, independent authors, or self-publishing platforms like Amazon Kindle Direct Publishing (KDP), utilizing software to convert text files into digital formats optimized for electronic devices.
You: quit
Bye! We exchanged 4 messages.
```

Compared with the code in [Chapter 4](ch04-lists-and-loops.md), three main steps are new. One adds the question to the list, one sends the whole list, and one adds the answer to the list. Those three steps are all it took for the AI to carry on a conversation.

```mermaid
flowchart TD
    subgraph messages["messages (a list of dictionaries)"]
        direction TB
        m1["role: user<br/>content:<br/>What is an e-book?"]
        m2["role: assistant<br/>content:<br/>An e-book is ..."]
        m3["role: user<br/>content:<br/>Who usually<br/>makes them?"]
        m1 ~~~ m2 ~~~ m3
    end
    messages -- "input=messages (the whole list)" --> ai["AI"]
    ai -- "answer" --> m4["append<br/>role: assistant<br/>content: ..."]
    m4 -.-> messages
```
*Figure 5-1: The message list in the chat loop above. With each exchange, the assistant's reply is appended back to `messages`, and the whole list goes to the AI every time.*

### The List Keeps Growing

The last line says there were 4 messages. Each exchange adds two more. As the conversation gets longer, so does the list you send each time, and the AI has more to read. Eventually, the list goes past the limit of what the AI can read at once.

You'll learn how to deal with that limit in Chapters 12 and 13. In [Chapter 13](ch13-prompts-and-conversations.md), you'll bring this message list back and finish the job by trimming off old messages.

## Summary

- A dictionary stores keys paired with values. Get a value with `dictionary[key]`, and use `get()` when the key might be missing.
- `items()` lets you loop over keys and values together. `in` checks whether a key is there.
- You can put dictionaries inside lists and lists inside dictionaries to hold complicated information. That shape is almost the same as JSON.
- A tuple is a list you can't change. A list of tuples is sorted by the first value (and by the second when the first values match). A set holds values with no repeats.
- A conversation is a list of `{"role": ..., "content": ...}` dictionaries. The AI knows about the earlier conversation only if you send the whole list each time. The memory lives in your code, not in the AI.

## Exercises

1. **One more book.** ★☆☆ You have a member dictionary, `{"name": "Sam Lee", "books_out": 9}`. If it won't go over the 10-item checkout limit, increase `books_out` by 1 and print the result. If it would go over the limit, print a message instead. Try changing `books_out` to `10` as well to make sure the `else` branch works.

2. **What's on today?** ★★☆ Using the event list from [Section 5.3](ch05-dictionaries-and-data-structures.md#s5-3), ask for a day (capitalized, like `Saturday`) and print the name and time of every event on that day. If there are no events that day, print "No events that day." (Hint: start with `found = False`, and change it to `True` when you find an event.)

3. **See the conversation so far.** ★★☆ Add a feature to the chat loop from [Section 5.5](ch05-dictionaries-and-data-structures.md#s5-5). When the user types `history`, don't ask the AI. Instead, print every message so far, one per line, as `role: content`. Watch for yourself how the message list builds up.
