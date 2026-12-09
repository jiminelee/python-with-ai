# Chapter 4: Lists and Loops

Say four new books arrived today, and you're putting them on the shelf. With what you learned in [Chapter 2](ch02-values-and-variables.md), you'd need four variables: `book1`, `book2`, `book3`, and `book4`. Now what if there were forty books? That's forty variables, plus forty lines to print the titles.

Two tools solve this problem. A list keeps many values together in one place, and a loop does the same thing over and over. Put them together, and your code stays the same length whether you have four books or four thousand. At the end of the chapter, you'll ask the AI several questions in one go, and then build a program that keeps chatting until you type `quit`.

Here's what you'll learn:

- How to make a list and get values out of it by position
- How to add values to a list, remove them, and sort them
- How to repeat work with `for` and `while`
- How to write a loop in one line with a list comprehension

The examples for this chapter are in `companion/ch04/ch04.ipynb`. Run the two **Setup** cells at the top first.

## 4.1 Making a List {#s4-1}

A **list** holds several values in order. You write it as values separated by commas, inside square brackets `[ ]`.

```python
shelf = ["Dune", "Emma", "Matilda", "Beloved"]

print(shelf)
print(len(shelf))
```

```
['Dune', 'Emma', 'Matilda', 'Beloved']
4
```

One name, `shelf`, now holds four books. The `len()` function that measured strings in [Chapter 2](ch02-values-and-variables.md) works on lists too. It tells you how many values the list holds.

### Getting Items by Position

Each value in a list is called an **element**. To get an element out, you put its position number in square brackets. That number is called an **index**.

```python
print(shelf[0])
print(shelf[3])
print(shelf[-1])
```

```
Dune
Beloved
Beloved
```

The first element's index is 0, not 1. Python, like most programming languages, starts counting at 0. This is the thing beginners trip over most, so until it feels natural, try saying "the first one is number 0" out loud.

A negative index counts from the end. `-1` is the last element, and `-2` is the second to last. You'll see `-1` a lot, because it gets you the last element without knowing how long the list is.

```mermaid
flowchart LR
    subgraph shelf["shelf"]
        direction LR
        a["Dune<br/>[0] / [-4]"] --- b["Emma<br/>[1] / [-3]"] --- c["Matilda<br/>[2] / [-2]"] --- d["Beloved<br/>[3] / [-1]"]
    end
```
*Figure 4-1: Positions in a list. Counting from the front, they're 0, 1, 2, 3. Counting from the back, they're -4, -3, -2, -1.*

What happens if you ask for `shelf[4]` in a list with four elements? The next cell is **(error on purpose)**.

```python
print(shelf[4])
```

```
IndexError: list index out of range
```

`IndexError` means "there's no element at that position." Since counting starts at 0, a list with four elements has 3 as its last index.

### Taking a Slice

You can also take several elements at once. This is called **slicing**. You write it as `[start:end]`, and the element at the end position isn't included.

```python
print(shelf[0:2])
print(shelf[1:3])
print(shelf[:2])
print(shelf[2:])
```

```
['Dune', 'Emma']
['Emma', 'Matilda']
['Dune', 'Emma']
['Matilda', 'Beloved']
```

`shelf[0:2]` gives you elements 0 and 1, the first two books. Leave out the start, and the slice begins at the front. Leave out the end, and it runs to the last element. So `shelf[:2]` is the first two books, and `shelf[2:]` is everything from element 2 on. Because the end position is never included, `[:2]` and `[2:]` fit together into the whole list, with nothing missing and nothing repeated.

## 4.2 Adding, Removing, and Sorting {#s4-2}

The books on a shelf change all the time. A list can change after you make it, too.

```python
shelf = ["Dune", "Emma", "Matilda", "Beloved"]  # start fresh

shelf.append("Holes")
print(shelf)

shelf.remove("Emma")
print(shelf)
```

```
['Dune', 'Emma', 'Matilda', 'Beloved', 'Holes']
['Dune', 'Matilda', 'Beloved', 'Holes']
```

`shelf.append("Holes")` adds an element to the end of the list, and `shelf.remove("Emma")` finds that value and takes it out. If the value isn't in the list, `remove()` gives you a `ValueError`. That's why the cell starts by making `shelf` again: you can run it as many times as you like.

You can also replace an item at a given position with `=`, like `shelf[0] = "Kindred"` (reset `shelf` afterward if you try it). That's a contrast with tuples, which you'll meet in [Chapter 5](ch05-dictionaries-and-data-structures.md).

You call `append` and `remove` by putting a dot (`.`) after the list's name. A function that belongs to a particular value like this is called a **method**. It's as if you're telling the list directly, "Hey, list, add this to your end." You'll see what a method really is in [Chapter 9](ch09-classes.md), when you learn about classes. For now, think of it as "a function you call with a dot after a value."

### Checking Whether Something's There

To check whether a list holds a certain value, use `in`. The result is a Boolean, which you met in [Chapter 3](ch03-making-decisions.md).

```python
print("Dune" in shelf)
print("Emma" in shelf)
```

```
True
False
```

We removed "Emma" a moment ago, so that one's `False`. You'll often see `in` together with `if`. For example, `if title in shelf:` says "if it's on the shelf" almost word for word.

### Sorting

```python
shelf.sort()
print(shelf)

page_counts = [412, 240, 324, 233]
print(sorted(page_counts))
print(sorted(page_counts, reverse=True))
print(page_counts)
```

```
['Beloved', 'Dune', 'Holes', 'Matilda']
[233, 240, 324, 412]
[412, 324, 240, 233]
[412, 240, 324, 233]
```

There are two ways to sort:

- `shelf.sort()` sorts the list itself. The original order is gone.
- `sorted(page_counts)` gives you a new, sorted list and leaves the original alone. Check the last line: `page_counts` is still in its original order.

Add `reverse=True`, and you get the biggest first, or reverse alphabetical order for strings. (You'll learn more about values written inside parentheses as `name=value` in [Chapter 6](ch06-functions.md).) Pick one or the other depending on whether you need to keep the original order.

### Checking the Checkout Limit

At the Willow Creek Library, you can borrow up to 10 items at a time. Put `len()` together with an if statement from [Chapter 3](ch03-making-decisions.md), and you can check the limit:

```python
checkout = ["Dune", "Matilda", "Holes"]
max_items = 10

if len(checkout) <= max_items:
    print(f"OK. You're borrowing {len(checkout)} items.")
else:
    print(f"Sorry, the limit is {max_items} items.")
```

```
OK. You're borrowing 3 items.
```

## 4.3 for Loops {#s4-3}

To print every title on the shelf, you need to do the same thing for each element in the list. That's what a **for loop** is for.

```python
for title in shelf:
    print("On the shelf:", title)
```

```
On the shelf: Beloved
On the shelf: Dune
On the shelf: Holes
On the shelf: Matilda
```

`for title in shelf:` means "take the elements out of `shelf` one at a time, call each one `title`, and run the block below." There are four elements, so the block runs four times. (The titles appear in alphabetical order because we sorted `shelf` and removed `"Emma"` in [Section 4.2](ch04-lists-and-loops.md#s4-2).) Like the `if` in [Chapter 3](ch03-making-decisions.md), the line ends with a colon, and the code to repeat is indented.

`title` is a variable that points to a different value each time around. You can name it whatever you like, but it reads well if you use the singular of the list's name. Each item on `shelf` is one title, so we call it `title`.

Anything `for` can take values out of one at a time is called an **iterable**. Lists are the classic example. Strings are iterable too, since you can take their characters out one at a time. The word shows up a lot in Python's documentation and in error messages, so it's worth remembering.

### range: Counting Numbers

When you want to repeat something a set number of times, use `range()`:

```python
for day in range(1, 6):
    print(f"Day {day}: read 25 pages")
```

```
Day 1: read 25 pages
Day 2: read 25 pages
Day 3: read 25 pages
Day 4: read 25 pages
Day 5: read 25 pages
```

`range(1, 6)` produces the numbers 1 through 5, one after another. Like slicing, it doesn't include the end number, 6. If you give it only one number, like `range(5)`, it counts from 0 to 4.

### enumerate: Numbering as You Go

To number the items in a list, use `enumerate()`:

```python
for number, title in enumerate(shelf, start=1):
    print(f"{number}. {title}")
```

```
1. Beloved
2. Dune
3. Holes
4. Matilda
```

`enumerate()` pairs each element with a number. So this time, `for` has two names after it, `number, title`. The numbers normally start at 0, but with `start=1` they start at 1, the way people usually count.

### zip: Two Lists Side by Side

Say you have one list of titles and a separate list of page counts. You can pair up the elements in matching positions and take them out together.

```python
titles = ["Dune", "Matilda", "Holes"]
pages = [412, 240, 233]

for title, page_count in zip(titles, pages):
    days = page_count // 25
    print(f"{title}: {days} full days at 25 pages a day")
```

```
Dune: 16 full days at 25 pages a day
Matilda: 9 full days at 25 pages a day
Holes: 9 full days at 25 pages a day
```

`zip()` works like a zipper. It meshes two lists together, one pair at a time: element 0 with element 0, element 1 with element 1, and element 2 with element 2. (If one list is shorter, `zip()` stops when the shorter list runs out.) Inside the loop, we're using the quotient operator and f-strings from [Chapter 2](ch02-values-and-variables.md).

### Adding Up as You Go

You can also use a loop to add values up one at a time:

```python
total = 0
for page_count in pages:
    total += page_count
print("Pages to read:", total)
```

```
Pages to read: 885
```

`total += page_count` is short for `total = total + page_count`. It means "add this to the current value and store the result back." There's also `-=` for subtracting the same way. Don't forget to start with `total = 0`. Without it, the first `+=` gives you a `NameError`.

Adding up a list of numbers is so common that Python has a function for it, `sum()`. `sum(pages)` also gives you 885. Likewise, `max(pages)` gives you the biggest value, 412, and `min(pages)` gives you the smallest, 233. Still, building the total yourself with a loop once shows you what functions like these do on the inside. You don't need to memorize all these helpers at once—you can look them up whenever you need them.

## 4.4 while Loops and break {#s4-4}

A `for` loop repeats "for each element in the list" or "a set number of times." But sometimes you don't know ahead of time how many times you'll need to repeat. That's when you use a **while loop**, which keeps going as long as its condition is `True`.

```python
pages_left = 100
day = 0

while pages_left > 0:
    day += 1
    pages_left -= 30
    print(f"Day {day}: {pages_left} pages left")
```

```
Day 1: 70 pages left
Day 2: 40 pages left
Day 3: 10 pages left
Day 4: -20 pages left
```

As long as there are pages left, you read 30 pages a day. But look at the last line. It says `-20 pages left`.

That happens because `while` checks its condition only before it starts the block. At the end of day 3, 10 pages were left, so the condition was `True`. The block ran for day 4, and subtracting 30 from 10 gave -20. Python doesn't check the condition again partway through the block. When a loop gives you strange results, ask yourself when the condition gets checked.

The answer itself, that you finish on day 4, is right. Only the output needs fixing. Try to work out how before you read the hint. (Hint: right after the line that subtracts 30, add `if pages_left < 0:`, and under it, set `pages_left = 0`.)

### Infinite Loops and break

If you put `True` where the condition goes, the loop repeats forever. That's called an **infinite loop**. A loop that never ends isn't much use, so you pair it with `break`, which stops the loop.

```python
requests = []

while True:
    title = input("Title to request (or 'done'): ")
    if title == "done":
        break
    requests.append(title)

print("You requested:", requests)
```

```
Title to request (or 'done'): Beloved
Title to request (or 'done'): Holes
Title to request (or 'done'): done
You requested: ['Beloved', 'Holes']
```

When you type `done`, `break` ends the loop right away, and Python moves on to the line after the loop. Until then, each title you type gets added with `append` to `requests`, which started out as an empty list, `[]`. This is a common pattern for jobs with no fixed end, like "keep going until the user says stop."

### Skipping One Round: continue

What if you press Enter in the input box without typing anything? The code above would add the empty string `""` to the list as if it were a title. This is where `continue` comes in.

```python
requests = []

while True:
    title = input("Title to request (or 'done'): ")
    if title == "done":
        break
    if title == "":
        continue
    requests.append(title)

print("You requested:", requests)
```

```
Title to request (or 'done'): Beloved
Title to request (or 'done'): 
Title to request (or 'done'): Holes
Title to request (or 'done'): done
You requested: ['Beloved', 'Holes']
```

Nothing was typed on the second line, and nothing went into the list. `continue` means "stop this round here and go back to the top of the loop." So the code skips the `append` below it and asks for a title again.

- `break` ends the loop completely. Python moves on to the line after the loop.
- `continue` skips only the current round. The loop keeps going.

`continue` works the same way in a `for` loop. It's a short way to say "skip this one and go on to the next," so you'll see it a lot in other people's code.

> **If it won't stop:** If you make a mistake and `break` never runs, the cell never finishes. If the running indicator next to the cell keeps spinning, click the **Interrupt** button at the top of the notebook to stop it.

## 4.5 List Comprehensions {#s4-5}

Making a new list with a loop is something you'll do all the time. Using the `pages` list (`[412, 240, 233]`) from [Section 4.3](ch04-lists-and-loops.md#s4-3), let's make a list of how many days it takes to read each book.

```python
days_needed = []
for page_count in pages:
    days_needed.append(page_count // 25)
print(days_needed)
```

```
[16, 9, 9]
```

That's three lines: make an empty list, loop, and `append`. You can do the same thing in one line:

```python
days_needed = [page_count // 25 for page_count in pages]
print(days_needed)
```

```
[16, 9, 9]
```

Making a list by putting a loop inside square brackets like this is called a **list comprehension**. Here's how to read it: "for each `page_count` in `pages`, collect `page_count // 25` into a list." The result is exactly the same as the three-line loop.

Add an `if` at the end, and you collect only the items that match a condition:

```python
short_titles = [title for title in shelf if len(title) <= 5]
print(short_titles)
```

```
['Dune', 'Holes']
```

That collects only the books whose titles are five characters or shorter (using the updated `shelf` from [Section 4.2](ch04-lists-and-loops.md#s4-2), where `"Emma"` was removed).

List comprehensions are short and handy. For now, you can always write a regular `for` loop instead, and when a comprehension gets long and hard to read, the loop is the better choice. But you do need to be able to read them. They show up often in other people's code, and the book's own code uses them again later—briefly in [Chapter 9](ch09-classes.md) and more regularly from [Chapter 15](ch15-embeddings-and-rag.md) on.

## 4.6 AI Practice: Many Questions, One Loop {#s4-6}

Now let's use a loop to call the AI several times. First, put the part that connects to the AI in a cell of its own. These two lines are the same as the start of every AI call cell so far. You only need to make the connection once, and then you can use it as many times as you like.

```python
from openai import OpenAI

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
```

### Asking About Each Topic in Turn

Let's get a tip for new members on each of several topics.

```python
topics = ["library cards", "e-books", "study rooms"]

for topic in topics:
    prompt = f"Give one short tip about {topic} for new library members."
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        reasoning={"effort": "none"},
    )
    print(f"[{topic}]")
    print(response.output_text)
    print()
```

The whole AI call has moved inside the `for` block, so it's indented one more level. Each time around, `topic` changes, and the code builds a new prompt from it with an f-string and sends it. The `print()` at the end has nothing in its parentheses, so it prints a blank line. It's there to put some space between the answers.

Here's one of the answers from when the book was tested:

```
[e-books]
Always check your local library's **digital catalog** or website before heading to the branch; many libraries allow you to borrow up to four ebooks at once, while physical items are limited to one per title.
```

It says many libraries let you borrow up to four e-books. The Willow Creek Library, though, lets you borrow up to five e-books and audiobooks. The AI isn't exactly wrong here. It answers from general knowledge it picked up in training, and it has no way of knowing our library's rules.

The fix for that is **RAG**, short for retrieval-augmented generation. The idea is to look up the right piece of text first and hand it to the AI along with your question. You'll build it in [Chapter 15](ch15-embeddings-and-rag.md), and it's what Library Q&A in [Chapter 17](ch17-final-project.md) is all about.

### Chatting Until You Type quit

This time, let's build a chat program with the `while True` and `break` from [Section 4.4](ch04-lists-and-loops.md#s4-4).

```python
print("Ask me anything. Type 'quit' to stop.")

while True:
    question = input("You: ")
    if question == "quit":
        break
    if not question:
        continue
    response = client.responses.create(
        model=AI_MODEL,
        input=question,
        reasoning={"effort": "none"},
    )
    print("AI:", response.output_text)

print("Bye!")
```

When the input box appears, type a question. If you press Enter with nothing typed, `if not question:` skips the turn (the [Chapter 3](ch03-making-decisions.md) shorthand for `if question == "":`). When you want to stop, type `quit`. End each question with something that sets the length of the answer, like "Answer in one sentence." Given an open-ended question with no length, a small model can keep writing for minutes.

When we tested this, we asked two questions in a row:

```
Ask me anything. Type 'quit' to stop.
You: What is an e-book? Answer in one sentence.
AI: An e-book is a digital publication, typically found on an electronic reading device or computer, that can be stored in a small format and accessed over the internet rather than printed on paper.
You: Who wrote it?
AI: I don't have enough context to answer who wrote it! Could you tell me:
- What specific work, book, article, or piece of content you're asking about?
- Or share the title/subject so I can identify its author for you! 📚✨
You: quit
Bye!
```

To the second question, "Who wrote it?", the AI answered that it didn't know what we meant. Even though the question is a little odd for e-books in general, a person would at least know you were still talking about e-books. The AI doesn't.

The reason is in the code. Each time around, `input=question` sent only the current question. The AI never got anything about what was said before. It looks like a conversation to us, but to the AI, every question comes from a stranger it's meeting for the first time.

For the AI to remember the conversation, you have to send everything said so far along with each question. To do that, you need a way to store who said what, all bundled together. That's what you'll learn in [Chapter 5](ch05-dictionaries-and-data-structures.md).

## Summary

- A list holds several values in order. Indexes start at 0, and negative indexes count from the end.
- Neither slicing with `[start:end]` nor `range(start, end)` includes the end number.
- Methods like `append`, `remove`, and `sort` change a list, and `in` checks whether a value is in it. `sorted()` leaves the original list alone.
- `for` repeats for each element, and `while` repeats as long as a condition holds. `break` ends a loop right away, and `continue` skips only the current round.
- `enumerate()` gives you a number with each item, and `zip()` takes items from two lists side by side.
- A list comprehension builds a list with a loop in a single line.
- If you send each question on its own, the AI can't remember the earlier conversation.

## Exercises

1. **A checkout list with a limit.** ★★☆ Ask for titles to borrow until the user types `done`, and store them in a list. The Willow Creek Library's checkout limit is 10 items, so once the list has 10, print a message and stop asking. At the end, print how many books were borrowed and their titles, one per line. (While testing, you can temporarily set the limit to 3 so you don't have to type ten titles.)

2. **Which books are overdue?** ★★☆ You know how many days it's been since each of four books was borrowed: Dune 10 days, Matilda 25, Holes 21, and Emma 30. Make a list of titles and a list of days. Then use `zip()` and `if` to print only the books past the 21-day loan period, along with how many days late each one is.

3. **One notice, three readers.** ★☆☆ Ask the AI to explain the library notice from [Chapter 3](ch03-making-decisions.md) in one sentence to each of three readers: "a 6-year-old," "a teenager," and "a busy adult." Put the readers in a list, and use one `for` loop to ask three times. Compare the three answers, and see whether any of them added something that isn't in the notice.
