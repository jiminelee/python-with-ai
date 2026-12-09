# Chapter 9: Classes

In [Chapter 5](ch05-dictionaries-and-data-structures.md), you stored a book as a dictionary. In [Chapter 6](ch06-functions.md), you wrote functions that did calculations about books. But the two lived separate lives. You had to pull the page count out yourself and pass it to `days_to_finish()`, and the function that changed a book's checkout status was somewhere else again. As the books and functions pile up, it gets hard to remember which function works on which dictionary.

Real books aren't like that. A book has a title and a page count, and it can be checked out or returned. Its data and the things you can do with it come as one package.

Python lets you bundle data and behavior together the same way. That's what classes are for. Once you've learned about classes, you'll see that the `client` and `response` you've been using all along were made from classes. At the end of the chapter, you'll build a `Chatbot` class that combines the memory from [Chapter 5](ch05-dictionaries-and-data-structures.md) with the system prompt from [Chapter 6](ch06-functions.md). That `Chatbot` becomes the heart of the API server in [Chapter 16](ch16-turning-your-ai-into-an-api.md).

Here's what you'll learn:

- Why classes and objects are useful
- How to make objects with `__init__` and `self`
- How to give objects things to do with methods
- How to extend a class with inheritance
- How to read the classes in the libraries you use

The examples for this chapter are in `companion/ch09/ch09.ipynb`. Run the two **Setup** cells at the top first.

## 9.1 Why Objects? {#s9-1}

Let's look at how we've been doing things so far.

```python
book = {"title": "Dune", "pages": 412, "checked_out": False}


def check_out(book: dict) -> None:
    book["checked_out"] = True


check_out(book)
print(book)
```

```
{'title': 'Dune', 'pages': 412, 'checked_out': True}
```

It works. But `check_out()` will take any dictionary at all. Hand it a member dictionary by mistake, and it'll happily add a `"checked_out"` key without any error. And to see everything you can do with a book, you have to hunt for functions scattered all over your code.

A **class** is a blueprint that says "this kind of thing holds this data and can do these things." Each real thing you make from that blueprint is called an **object**. If the `Book` class is the blueprint, then Dune and Matilda are objects made from it.

You've actually been using objects all along. The string `"Dune"` is an object. So is a list, and so is a date from [Chapter 8](ch08-errors-and-modules.md). Methods you called with a dot, like `"Dune".upper()`, were things those objects could do. In this chapter, you'll design objects like that yourself.

## 9.2 A Class, `__init__`, and `self` {#s9-2}

```python
class Book:
    def __init__(self, title: str, author: str, pages: int):
        self.title = title
        self.author = author
        self.pages = pages
        self.checked_out = False


dune = Book("Dune", "Frank Herbert", 412)
matilda = Book("Matilda", "Roald Dahl", 240)

print(dune.title, dune.pages)
print(matilda.title, matilda.checked_out)
print(type(dune))
```

```
Dune 412
Matilda False
<class '__main__.Book'>
```

Let's go through it a line at a time:

- `class Book:` defines a class called `Book`. By convention, class names capitalize the first letter of each word, like `Book`, `LibraryCard`, and `EBook`. That's different from the snake case used for variables and functions (like `books_out`), so you can tell them apart at a glance.
- The `def __init__(...)` inside the class is a special method that runs automatically when an object is made. Its name has two underscores before and after it. Its job is to get a new object ready. (By convention, `__init__` doesn't need a `-> None` return type hint.)
- `self` is "the very object being made right now." `self.title = title` means "store the value we were given in this object's `title`." A variable that belongs to an object like this is called an **attribute**.
- When you call the class's name like a function, as in `Book("Dune", "Frank Herbert", 412)`, you get a new object. That's when `__init__` runs, and the three arguments go into `title`, `author`, and `pages`. Python fills in `self` for you, so you don't pass it.

You get an object's attributes with a dot, as in `dune.title`. `dune` and `matilda` were made from the same blueprint, but each one has its own values. `type(dune)` tells you it's an object made from the `Book` class (`__main__` means it was defined right here in this notebook).

```mermaid
flowchart TD
    cls["class Book<br/>(the blueprint)<br/>title, author, pages, checked_out"]
    cls --> a["dune<br/>title = Dune<br/>pages = 412<br/>checked_out = False"]
    cls --> b["matilda<br/>title = Matilda<br/>pages = 240<br/>checked_out = False"]
```
*Figure 9-1: One class (the blueprint) produces many objects, and each object has its own values.*

`checked_out` isn't passed in as an argument. `__init__` sets it to `False`, since nobody has borrowed a brand-new book yet.

### Getting an Attribute Name Wrong

The next cell is **(error on purpose)**.

```python
print(dune.titel)
```

```
AttributeError: 'Book' object has no attribute 'titel'
```

`AttributeError` means "this object has no attribute by that name." It's almost always a typo. In recent versions of Python, the message often suggests the right name too, as in `Did you mean: 'title'?`

## 9.3 Methods {#s9-3}

Now let's put the things a book can do inside the class. A function defined inside a class is called a **method**. It's the same thing we described in [Chapter 4](ch04-lists-and-loops.md) as "a function you call with a dot after a value."

```python
class Book:
    def __init__(self, title: str, author: str, pages: int):
        self.title = title
        self.author = author
        self.pages = pages
        self.checked_out = False

    def check_out(self) -> bool:
        if self.checked_out:
            print(f"Sorry, {self.title} is already checked out.")
            return False
        self.checked_out = True
        print(f"You checked out {self.title}.")
        return True

    def return_book(self) -> None:
        self.checked_out = False
        print(f"Thanks for returning {self.title}.")

    def days_to_finish(self, pages_per_day: int = 25) -> int:
        days = self.pages // pages_per_day
        if self.pages % pages_per_day > 0:
            days += 1
        return days
```

You define a method the same way you define a function, except that its first parameter is always `self`. Inside a method, you can read and change the object's attributes, like `self.checked_out` and `self.pages`. `days_to_finish()` is the function from [Chapter 6](ch06-functions.md) moved into the class, but instead of taking the page count as an argument, it uses `self.pages`. The book knows its own page count, after all.

```python
dune = Book("Dune", "Frank Herbert", 412)

dune.check_out()
dune.check_out()
dune.return_book()
print(dune.days_to_finish(), "days at 25 pages a day")
```

```
You checked out Dune.
Sorry, Dune is already checked out.
Thanks for returning Dune.
17 days at 25 pages a day
```

When you call `dune.check_out()`, Python puts `dune` into `self` and runs the method. On the second call, `self.checked_out` was already `True`, so it said the book is already checked out. The object remembers its own state and acts differently depending on that state.

Now there's no way to pass a member dictionary to `check_out()` by mistake, because the method exists only on book objects. And everything you can do with a book is gathered in one place, the `Book` class.

### Putting Objects in a List

You can put objects in a list, the same as numbers or strings. Let's make the three books on the shelf into a list of `Book` objects.

```python
shelf = [
    Book("Dune", "Frank Herbert", 412),
    Book("Matilda", "Roald Dahl", 240),
    Book("Holes", "Louis Sachar", 233),
]

shelf[1].check_out()

for book in shelf:
    if book.checked_out:
        print(f"{book.title}: checked out")
    else:
        print(f"{book.title}: about {book.days_to_finish()} days to read")
```

```
You checked out Matilda.
Dune: about 17 days to read
Matilda: checked out
Holes: about 10 days to read
```

- `shelf[1]` is the second element of the list, the Matilda object. We tacked `.check_out()` right onto it to call the method.
- `for book in shelf:` is the same loop as in [Chapter 4](ch04-lists-and-loops.md). This time, though, what comes out is an object, not a string. So you can read attributes like `book.title` and `book.checked_out`, and call methods like `book.days_to_finish()`.
- Each object remembers its own state, so only Matilda shows up as checked out.

In [Chapter 5](ch05-dictionaries-and-data-structures.md), you stored one book as a dictionary and several books as a list of dictionaries. Now you can store them as a list of objects, too. The difference is that an object carries around the things it can do (its methods) along with its data. The server in [Chapter 16](ch16-turning-your-ai-into-an-api.md) uses this same idea one step further. It keeps one chatbot object for each person chatting, all stored in a dictionary.

> **If you changed a method,** run the cell that defines the class again, and then run the cell that makes the objects again too. Objects you've already made still follow the old blueprint.

## 9.4 A Taste of Inheritance {#s9-4}

The Willow Creek Library has e-books too. An e-book is still a book. It has a title, an author, and a page count, and you work out how long it takes to read in the same way. What's different is that it has a file size, and checking one out sends it to the library app.

In a case like this, you don't have to write `Book` all over again. You can inherit from it and change only what's different. This is called **inheritance**.

```python
class EBook(Book):
    def __init__(self, title: str, author: str, pages: int, file_mb: float):
        super().__init__(title, author, pages)
        self.file_mb = file_mb

    def check_out(self) -> bool:
        print(f"Sending {self.title} ({self.file_mb} MB) to the library app.")
        return True


kindred = EBook("Kindred", "Octavia E. Butler", 288, 1.8)
kindred.check_out()
kindred.check_out()
print(kindred.days_to_finish())
print(isinstance(kindred, Book))
```

```
Sending Kindred (1.8 MB) to the library app.
Sending Kindred (1.8 MB) to the library app.
12
True
```

- `class EBook(Book):` means "`EBook` inherits from `Book`." `Book` is called the **parent class**, and `EBook` the **child class**.
- `super().__init__(title, author, pages)` calls the parent's `__init__` to set up the shared attributes. Then the code adds `file_mb`, which only e-books have.
- `check_out()` is defined again in the child class, so `EBook` objects run the new version. Here we assume several people can borrow an e-book at the same time, so it doesn't check whether the book is already checked out.
- `days_to_finish()` isn't defined again, so e-books use the parent's version as is.

`isinstance(kindred, Book)` is `True`, too. An e-book is a kind of book.

> **If this feels abstract,** that's fine. Read it once and move on. You'll meet it again as `class Review(BaseModel):` in [Chapter 14](ch14-structured-output.md), and then it'll have a purpose.

Inheritance is powerful, but this is as far as this book takes it. You'll spend far more time reading classes that libraries have built than designing inheritance yourself. Remember how `APITimeoutError` in [Chapter 8](ch08-errors-and-modules.md) was a kind of `APIConnectionError`? That's inheritance. It's why `except APIConnectionError` could catch both.

## 9.5 Classes in the Libraries You Use {#s9-5}

Now let's take another look at the code you've been using since [Chapter 1](ch01-running-ai-on-your-computer.md).

```python
from openai import OpenAI

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
response = client.responses.create(
    model=AI_MODEL,
    input="Say hello in five words.",
    reasoning={"effort": "none"},
)

print(type(client))
print(type(response))
print(response.output_text)
```

```
<class 'openai.OpenAI'>
<class 'openai.types.responses.response.Response'>
Hello! I am here to help you today.
```

(The model used eight words instead of five—small models often miss word counts.)

- `OpenAI(...)` is a class name called like a function, the same way as `Book("Dune", ...)` in [Section 9.2](ch09-classes.md#s9-2). The two keyword arguments went into `__init__`, and out came a `client` object that remembers the AI server's address and key.
- `client.responses.create(...)` calls the `create()` method on the `responses` attribute of the `client` object. The dots chain together because there's an object inside an object.
- The `response` that `create()` returns is an object of the `Response` class. `response.output_text` is an attribute of that object.

`response` holds more than the answer:

```python
print(response.model)
print(response.status)
print(response.usage.input_tokens, "tokens in")
print(response.usage.output_tokens, "tokens out")
```

```
qwen3.5:4b
completed
18 tokens in
11 tokens out
```

It tells you which model answered, whether it finished its answer, and even how much text went back and forth, counted in **tokens**. You'll learn about tokens in [Chapter 12](ch12-openai-compatible-api-basics.md). On cloud AI services, these numbers are what you pay for.

Curious what an object from some library holds? Pass the object to `help()` from [Chapter 6](ch06-functions.md). Or use `type()` to see its class name, and look that up in the documentation.

Objects are everywhere:

```python
from datetime import date

today = date.today()
print(type(today), today.year)
print(type("Dune"), "Dune".upper())
print(type([1, 2]))
```

```
<class 'datetime.date'> 2026
<class 'str'> DUNE
<class 'list'>
```

A date has a `year` attribute, and a string has an `upper()` method. In Python, every value is an object. Once you know about classes, you can work your way through any library you've never seen before by asking, "What does this object hold, and what can it do?"

One more piece of syntax is worth a heads-up. When you build a web server in [Chapter 16](ch16-turning-your-ai-into-an-api.md), you'll see a line like `@app.get("/hello")` above a function. It's called a **decorator**, and [Section 16.2](ch16-turning-your-ai-into-an-api.md#s16-2) explains how to read one. You don't need it before then.

## 9.6 AI Practice: A Chatbot Class {#s9-6}

In [Chapter 5](ch05-dictionaries-and-data-structures.md), a message list let the AI remember the conversation. In [Chapter 6](ch06-functions.md), a system prompt set its tone. But to run two chatbots, you'd have to keep track of two message lists and two system prompts separately. Let's put both inside a single chatbot object.

```python
class Chatbot:
    def __init__(self, personality: str):
        self.personality = personality
        self.messages = []

    def ask(self, question: str) -> str:
        self.messages.append({"role": "user", "content": question})
        response = client.responses.create(
            model=AI_MODEL,
            input=self.messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
        )
        answer = response.output_text
        self.messages.append({"role": "assistant", "content": answer})
        return answer

    def reset(self) -> None:
        self.messages = []
```

- The `personality` attribute holds the chatbot's system prompt.
- The `messages` attribute is the chatbot's memory, the message list from [Chapter 5](ch05-dictionaries-and-data-structures.md). A new chatbot starts with an empty memory.
- The `ask()` method adds the question to memory, sends the personality and the whole memory to the AI, adds the answer to memory, and hands the answer back. The three lines from [Chapter 5](ch05-dictionaries-and-data-structures.md) and the `instructions` from [Chapter 6](ch06-functions.md) now live in one method.
- The `reset()` method clears the memory.

It uses the `client` made in [Section 9.5](ch09-classes.md#s9-5) above.

```mermaid
flowchart LR
    q["bot.ask(question)"] -- "question" --> m
    subgraph bot["Chatbot object"]
        p["self.personality"]
        m["self.messages"]
    end
    p -- "instructions=" --> ai["AI"]
    m -- "input=" --> ai
    ai -- "answer" --> m
    m -. "answer" .-> q
```
*Figure 9-2: A Chatbot object holds a personality and a memory. When you call ask(), it adds the question to its memory and sends the personality and memory to the AI together. It adds the answer to its memory too, and then hands it back to whoever called ask().*

### Two Chatbots with Different Personalities

```python
helper = Chatbot(
    "You are the help desk at Willow Creek Library. "
    "Answer in one or two plain sentences."
)
pirate = Chatbot(
    "You are a pirate who tells stories at Story Time. "
    "Answer in one or two sentences."
)

print("Helper:", helper.ask("What is a library card for?"))
print("Pirate:", pirate.ask("What is a library card for?"))
```

```
Helper: A library card allows you to borrow books and use library resources like computers, study rooms, and Wi-Fi. You can also access our online databases, attend programs, and get help finding information at the desk.
Pirate: Ahoy there, matey! A library card be your golden ticket to treasure troves of knowledge where you can borrow tales from far-flung lands without sailin' across the seas yourself.
```

They're made from the same class, but they have different personalities, so they answer the same question differently. Notice, too, that two strings written side by side inside parentheses get joined into one. That's a handy way to write a system prompt that doesn't fit on one line.

Now let's ask only the helper a follow-up question.

```python
print("Helper:", helper.ask("Do I need one to read in the library?"))
print(len(helper.messages), "messages in helper's memory")
print(len(pirate.messages), "messages in pirate's memory")
```

```
Helper: No, a library card is not required to enter the building or browse materials freely on the shelves. However, you will likely need your card to check out books, use computers or Wi-Fi, and access digital resources online.
4 messages in helper's memory
2 messages in pirate's memory
```

The helper carried on from the earlier conversation, and there are 4 messages in its memory. The pirate's memory still has 2. Like the books in [Section 9.2](ch09-classes.md#s9-2), each chatbot object has its own memory. That's also what makes it possible for the server in [Chapter 16](ch16-turning-your-ai-into-an-api.md) to give each person their own chatbot object when lots of people are chatting at once.

The answer itself isn't quite right for our library, though. At the Willow Creek Library, the Wi-Fi is free and has no password, so you don't need a card for it. The chatbot is guessing from libraries in general, a problem we'll come back to at the end of this section.

### A Chat Loop with Chatbot

```python
bot = Chatbot("You are a friendly librarian. Use plain text. Keep it short.")
print("Ask me anything. Type 'quit' to stop, 'reset' to start over.")

while True:
    question = input("You: ").strip()
    if question.lower() == "quit":
        break
    elif question.lower() == "reset":
        bot.reset()
        print("(Starting a new conversation.)")
    elif question:
        print("Librarian:", bot.ask(question))
```

```
Ask me anything. Type 'quit' to stop, 'reset' to start over.
You: Can I borrow e-books?
Librarian: Yes, you can! Many local libraries offer free e-book lending through apps like Libby or OverDrive. Just create a library card (if you don't have one) and download the app to start reading instantly. Do you know which specific app your library uses?
You: How many at a time?
Librarian: Usually, you can borrow between 2 to 5 e-books at once, depending on your local library's rules. Some places also let you "refresh" a checked-out book by borrowing it again before the due date, so you won't be stuck without reading for too long!
You: quit
```

This is a lot shorter than the chat loop in [Chapter 5](ch05-dictionaries-and-data-structures.md). `Chatbot` takes care of the message list, and the loop only has to worry about input and output.

Look at the second answer. It says "usually 2 to 5, depending on your library." As in [Chapter 4](ch04-lists-and-loops.md), this chatbot doesn't know the Willow Creek Library's rules (up to 5 e-books). It has a personality and a memory now, but it still knows nothing about our library. In [Chapter 15](ch15-embeddings-and-rag.md), you'll learn how to have the AI read the library's guide and answer from it, and in [Chapter 17](ch17-final-project.md), you'll use that to finish the service.

`Chatbot` keeps growing throughout this book. In [Chapter 13](ch13-prompts-and-conversations.md), you'll trim its memory so it doesn't get too long, and add a feature that streams the answer as it's written. In [Chapter 16](ch16-turning-your-ai-into-an-api.md), you'll copy that `Chatbot` as is into an API server.

> **Checkpoint.** Classes are the hardest idea in Part 1, and [Chapter 16](ch16-turning-your-ai-into-an-api.md) builds on them. Before you move on, check that you can do three things. Write a small class with an `__init__` and one method, and make an object from it. Say what `self` means inside a method. Open the `Chatbot` class from [Section 9.6](ch09-classes.md#s9-6) and point to the line where the conversation is remembered. If one of these still feels shaky, reread that section and try the matching exercise first.

## Summary

- A class is a blueprint that bundles data (attributes) with the things it can do (methods). An object is each real thing made from that blueprint.
- `__init__` runs when an object is made and sets up its attributes. `self` means "this object itself."
- A method is a function whose first parameter is `self`. Objects remember their own state and act based on it.
- Inheritance takes a parent class and changes only what's different. The kinds of exceptions in a library are built with inheritance too.
- `client`, `response`, strings, and dates are all objects. You can find out what they hold with `type()` and `help()`.
- The `Chatbot` class holds a personality (the system prompt) and a memory (the message list) in one object. Each object has its own memory.

## Exercises

1. **A Member class.** ★★☆ Write a `Member` class that takes a name and a checkout limit (10 by default). Give it a list attribute that holds the titles of borrowed books. Add a `borrow()` method that adds a book only if it won't go over the limit, and a `give_back()` method that removes a book (check `if title in ...` first so returning a book that wasn't borrowed doesn't raise a `ValueError`). Make a member with a limit of 2, try borrowing three books, and check the result.

2. **An Event class.** ★☆☆ Turn the events from [Chapter 5](ch05-dictionaries-and-data-structures.md) into a class. Give it attributes for the name, day, and time. Add a `describe()` method that returns a string like `"Story Time: Wednesday at 10:30"`, and an `is_on()` method that takes a day and returns whether the event happens that day. `is_on()` should ignore uppercase vs. lowercase and stray spaces ([Chapter 7](ch07-strings-and-files.md)).

3. **Saving a Chatbot's memory.** ★★★ Add the JSON saving you learned in [Chapter 7](ch07-strings-and-files.md) to the `Chatbot` from [Section 9.6](ch09-classes.md#s9-6) (remember to `import json` first). Write a `save()` method that saves the memory to a file and a `load()` method that loads it from a file. Save one chatbot's conversation, load it into a new chatbot, and ask a follow-up question.
