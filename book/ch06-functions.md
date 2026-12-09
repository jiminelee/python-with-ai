# Chapter 6: Functions

Every time you've asked the AI something since [Chapter 1](ch01-running-ai-on-your-computer.md), you've copied the same cell. It's the one that starts with `from openai import OpenAI` and ends with `print(response.output_text)`. The only line that changed was `input=`.

If six out of seven lines stay the same, do you really need to copy them every time? And if you ever want to change the thinking setting, you'd have to track down every copy and fix each one.

The fix is a **function**, which bundles repeated code in one place and gives it a name. And as [Chapter 1](ch01-running-ai-on-your-computer.md) promised, you'll finally read the AI call cell line by line. You've been treating it as a fill-in-the-blank form. By the end of the chapter, you'll have turned it into a single function called `ask_ai()`.

Here's what you'll learn:

- How to define a function and call it
- How to take values through parameters and hand back results with `return`
- How default values and keyword arguments work, and how to read `*args`
- Where a variable can be seen and where it can't
- What type hints and `None` are

The examples for this chapter are in `companion/ch06/ch06.ipynb`. Run the two **Setup** cells at the top first.

## 6.1 Defining and Calling a Function {#s6-1}

In [Chapter 2](ch02-values-and-variables.md), we described a function as "a command you call by putting parentheses after its name." `print()`, `len()`, and `input()` are functions that come with Python. Now let's make one of our own.

```python
def welcome():
    print("Welcome to Willow Creek Library!")
    print("Ask us anything at the help desk.")
```

Run this cell, and nothing prints. That's because you've only **defined** the function.

- `def` means "define a function."
- `welcome` is the function's name. Function names follow the same rules as variable names.
- After the parentheses and the colon, the indented block is what the function does. It's the same shape as an `if` block in [Chapter 3](ch03-making-decisions.md).

Defining a function is like making a promise: "from now on, `welcome` means doing these things." To actually get the work done, you have to **call** the function.

```python
welcome()
welcome()
```

```
Welcome to Willow Creek Library!
Ask us anything at the help desk.
Welcome to Willow Creek Library!
Ask us anything at the help desk.
```

We called it twice, so the block ran twice. If you want to change the welcome message, you change the definition, and none of the places that call it need to change. That's the biggest reason to use functions.

In a notebook, you have to run the cell with the definition before you can call the function. Skip the definition cell, and you'll get the `NameError` you saw in [Chapter 2](ch02-values-and-variables.md).

## 6.2 Parameters and Return Values {#s6-2}

To put a member's name in the welcome message, you need to hand the function a value.

```python
def welcome_member(name):
    print(f"Welcome back, {name}!")

welcome_member("Sam")
welcome_member("Priya")
```

```
Welcome back, Sam!
Welcome back, Priya!
```

The `name` inside the parentheses after the function's name is called a **parameter**. It has the same name as the "model parameters" from [Chapter 1](ch01-running-ai-on-your-computer.md), but it's a different thing. The values you put in when you call the function, like `"Sam"` and `"Priya"`, are called **arguments**. Each time you call the function, the argument goes into the parameter `name`, and the same code runs with a different name.

### Handing Back a Result with return

In [Chapter 3](ch03-making-decisions.md)'s Exercise 1, you worked out how many days it takes to finish a book. Let's turn that calculation into a function.

```python
def days_to_finish(total_pages, pages_per_day):
    days = total_pages // pages_per_day
    if total_pages % pages_per_day > 0:
        days += 1
    return days

needed = days_to_finish(432, 25)
print(needed)
print(needed <= 21)
```

```
18
True
```

`return days` hands the calculated value back to wherever the function was called. That value is called the **return value**. In `needed = days_to_finish(432, 25)`, the 18 the function handed back went into `needed`, and then we used it to compare against the 21-day loan period.

When there are several parameters, you separate them with commas, and the arguments are matched up in order. 432 goes into `total_pages`, and 25 goes into `pages_per_day`.

```mermaid
flowchart LR
    a["432, 25<br/>(arguments)"] --> f["days_to_finish(total_pages, pages_per_day)<br/>days = ...<br/>return days"]
    f --> r["18<br/>(return value)"]
```
*Figure 6-1: A function takes arguments, does its work, and hands back one value with return.*

### print and return Are Different

When people write their first functions, the thing that confuses them most is the difference between `print` and `return`. Here's a function that prints its result but doesn't return it:

```python
def show_days(total_pages, pages_per_day):
    print(total_pages // pages_per_day)

result = show_days(400, 25)
print(result)
```

```
16
None
```

The 16 is what the `print()` inside the function showed on the screen. But `result` holds `None`. A function without `return` doesn't hand anything back when it finishes, so Python hands back `None`, the value that means "no value." It's the same `None` you saw with `get()` in [Chapter 5](ch05-dictionaries-and-data-structures.md).

`print` shows something to a person. `return` hands something to the program. If you want to use a result somewhere else, you have to `return` it.

### Leaving Out an Argument

The next cell is **(error on purpose)**. The function has two parameters, but we gave it only one argument.

```python
days_to_finish(432)
```

```
TypeError: days_to_finish() missing 1 required positional argument: 'pages_per_day'
```

It tells you exactly what's wrong: one argument, `pages_per_day`, is missing. Look for the parameter name in the error message, and you'll know what you left out.

## 6.3 Default Values and Keyword Arguments {#s6-3}

If most members read about 25 pages a day, typing 25 every time gets old. Give a parameter a **default value**, and the function uses that value whenever you leave the argument out.

```python
def days_to_finish(total_pages, pages_per_day=25):
    days = total_pages // pages_per_day
    if total_pages % pages_per_day > 0:
        days += 1
    return days

print(days_to_finish(432))
print(days_to_finish(432, 40))
```

```
18
11
```

Writing `=value` after a parameter, as in `pages_per_day=25`, sets its default. Pass one argument, and the function uses 25. Pass two, and it uses the one you gave it. Parameters with default values have to come after the ones without.

### Passing Arguments by Name

When you pass arguments, you can also put the parameter's name in front. This is called a **keyword argument**.

```python
print(days_to_finish(total_pages=432, pages_per_day=40))
print(days_to_finish(pages_per_day=40, total_pages=432))
```

```
11
11
```

With names attached, the order doesn't matter. It's also clear which value is which, so keyword arguments make calls with lots of arguments easier to read.

You've already used keyword arguments plenty of times. `enumerate(shelf, start=1)` and `sorted(..., reverse=True)` in [Chapter 4](ch04-lists-and-loops.md) both use them, and so does the `client.responses.create(model=AI_MODEL, input=...)` you've been writing since [Chapter 1](ch01-running-ai-on-your-computer.md).

### Reading a Built-in Function: *args

To use a function someone else wrote, you need to know what parameters it takes. `help()` shows you a function's documentation. Here's the documentation for `print`:

```python
help(print)
```

```
Help on built-in function print in module builtins:
print(*args, sep=' ', end='\n', file=None, flush=False)
    Prints the values to a stream, or to sys.stdout by default.
    sep
      string inserted between values, default a space.
    end
      string appended after the last value, default a newline.
    ...
```

The second line lists the parameters of `print`. With what you know now, you can read most of it. `sep=' '` and `end='\n'` are parameters with default values.

The new thing is `*args`. A parameter with a star in front of it means "takes any number of arguments." It's what let you pass several values to `print` in [Chapter 2](ch02-values-and-variables.md), as in `print("Shelf", 7, "Row", 3)`.

In documentation, you'll also see `**kwargs`, with two stars, which means "takes any number of keyword arguments." In the main text of this book, you won't need to write these yourself. You only need to be able to read them.

Now try the keyword arguments from the documentation:

```python
print("Dune", "Emma", "Holes", sep=" | ")
print("Loading", end="...")
print("done")
```

```
Dune | Emma | Holes
Loading...done
```

`sep` is the text to put between values, and `end` is the text to put at the end. The default for `end`, `'\n'`, is a special character that means "new line." So every `print()` so far has ended its line. Once we changed it with `end="..."`, the next `print()` picked up on the same line.

## 6.4 Where Variables Live {#s6-4}

A variable you make inside a function can't be seen outside it. Here's a function that counts overdue books:

```python
def count_late(days_list):
    late = 0
    for days in days_list:
        if days > 21:
            late += 1
    return late

print(count_late([10, 25, 21, 30]))
```

```
2
```

Inside the function, we made a variable called `late` to keep count. What if we try to print `late` outside the function? The next cell is **(error on purpose)**.

```python
print(late)
```

```
NameError: name 'late' is not defined
```

`late` is a **local variable**, one that lives only inside the function. When the function finishes, it's gone. The parameter `days_list` works the same way. The only way to get a result out of a function is `return`.

It's different the other way around. A function can read a variable that was made outside it.

```python
loan_days = 21

def is_late(days_borrowed):
    return days_borrowed > loan_days

print(is_late(25))
```

```
True
```

`loan_days` was made outside the function, but the function could read it. A variable like this, visible everywhere, is called a **global variable**. The `AI_MODEL` in the Setup cells you've been using since [Chapter 1](ch01-running-ai-on-your-computer.md) is a global variable too.

Still, avoid changing a global variable from inside a function. (Assigning to that name inside a function makes a new local variable, or raises `UnboundLocalError` if you also read it.) Even when you do change outside state, it gets hard to keep track of which function changed it and when. A good habit is to take the values a function needs as parameters and send the result back with `return`. A function written that way gives the same result for the same arguments, no matter what's going on outside it.

## 6.5 Type Hints and None {#s6-5}

Say someone else wants to use the `days_to_finish()` function from [Section 6.3](ch06-functions.md#s6-3). Should they pass `total_pages` as the number `432` or the string `"432"`? Do they get back an integer, or a string like `"18 days"`? There's no way to tell without reading the inside of the function.

You can write that information right into the function's definition. This is called a **type hint**. Here are the earlier functions again, with type hints.

```python
def days_to_finish(total_pages: int, pages_per_day: int = 25) -> int:
    days = total_pages // pages_per_day
    if total_pages % pages_per_day > 0:
        days += 1
    return days


def is_late(days_borrowed: int) -> bool:
    return days_borrowed > 21


print(days_to_finish(432), is_late(25))
```

```
18 True
```

- `total_pages: int` means "pass an integer for `total_pages`." You put a colon and the type after the parameter's name.
- If there's a default value, the `=` and the default come after the type, as in `pages_per_day: int = 25`.
- `-> int` means "this function returns an integer." `is_late()` returns `True` or `False`, so it's `-> bool`.

You use the same type names you learned in Chapters 2 and 3, like `int`, `str`, and `bool`. Lists and dictionaries are `list` and `dict`. To say what a list holds, add square brackets: `list[str]` is a list of strings, and `list[dict]` is a list of dictionaries. You'll see shapes like these a lot from [Chapter 11](ch11-the-internet-and-apis.md) on. The two blank lines between the functions are a common way to space out several functions in a row.

The functions do exactly what they did before. Python doesn't check type hints when it runs your code. If you pass a string, as in `days_to_finish("432")`, it'll still start running (and then fail with a `TypeError` when it tries to do the math).

Type hints are for people reading the code, and for VS Code. Hover over a function's name in VS Code, and you'll see this information. If you turn on VS Code's type checking setting, it can even underline a call that passes the wrong kind of value.

### Functions That Return None

A function that doesn't return a value (like `welcome_member()` from [Section 6.2](ch06-functions.md#s6-2)) uses `-> None` as its return type hint. You'll also often write functions that return `None` when they can't find what they were looking for. `get()` in [Chapter 5](ch05-dictionaries-and-data-structures.md) worked that way.

```python
def find_event(day: str) -> str | None:
    if day == "Saturday":
        return "Teen Code Club"
    return None

print(find_event("Saturday"))
print(find_event("Sunday"))
```

```
Teen Code Club
None
```

`-> str | None` is a promise: "I'll return a string, or `None` if I can't find one." Read the vertical bar `|` as "or." From the hint alone, anyone using this function knows they might get `None` and should be ready for it.

To be ready for it, you check whether the value you got back is `None`:

```python
event = find_event("Sunday")
if event is None:
    print("No event that day.")
else:
    print("Event:", event)
```

```
No event that day.
```

To check for `None`, use **`is`** instead of `==`. `event is None` asks, "is `event` that one `None`?" To check that something isn't `None`, use `is not None`. There's only one `None` in all of Python, so comparing with `is` is the Python convention. Starting in [Chapter 14](ch14-structured-output.md), you'll write several functions that return `None` when the AI doesn't give the answer you wanted, and you'll check them this way each time.

From this chapter to the end of the book, nearly every function we define gets type hints. Pydantic in [Chapter 14](ch14-structured-output.md) and FastAPI in [Chapter 16](ch16-turning-your-ai-into-an-api.md) read these type hints to check data. For now, they work like documentation. By then, they'll be doing real work.

## 6.6 AI Practice: Building ask_ai() {#s6-6}

Now for the goal of this chapter: turning the AI call cell you've been copying since [Chapter 1](ch01-running-ai-on-your-computer.md) into a function. First, as promised, let's read the cell one line at a time. You can read every line now.

```python
from openai import OpenAI
```

This brings in something called `OpenAI` from the `openai` library. It's how you use code that someone else wrote. You'll write a line like this yourself for the first time in [Chapter 7](ch07-strings-and-files.md), and learn the details in [Chapter 8](ch08-errors-and-modules.md).

```python
client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
```

This calls `OpenAI()` with two keyword arguments to make a **client**, the thing that connects to the AI, and stores it in a variable called `client`. `base_url` says where to connect, and `api_key` is the key to use when connecting.

```python
response = client.responses.create(
    model=AI_MODEL,
    input=prompt,
    reasoning={"effort": "none"},  # answer right away, no long "thinking"
)
```

`client.responses.create()` is the method that sends a request to the AI. All its arguments are keyword arguments. `model` is the model to use, `input` is what to send, and `reasoning` sets thinking mode. `{"effort": "none"}` is a dictionary, which you learned about in [Chapter 5](ch05-dictionaries-and-data-structures.md). You can break lines inside parentheses, so each argument gets its own line.

```python
print(response.output_text)
```

Whatever `create()` returns goes into `response`, and the `output_text` inside it is the AI's answer. Getting a value out with a dot, as in `response.output_text`, will make sense once you learn about classes in [Chapter 9](ch09-classes.md).

Now let's turn this cell into a function. The part that changes, the question, becomes a parameter, and the answer gets returned instead of printed. We'll put type hints from [Section 6.5](ch06-functions.md#s6-5) on it from the start.

```python
from openai import OpenAI

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)


def ask_ai(prompt: str) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        reasoning={"effort": "none"},
    )
    return response.output_text
```

Read the type hints first. `prompt: str` means you pass the question as a string, and `-> str` means the answer comes back as a string. From the function's first line alone, you can tell it returns only the text, not the whole `response` object.

We made the client once, outside the function. There's no need to make a new connection every time the function is called. The function can use `client` because it's reading a global variable, as in [Section 6.4](ch06-functions.md#s6-4).

Now all it takes is one line with a question:

```python
answer = ask_ai("What is a library card? Answer in one sentence.")
print(answer)
```

```
A library card is an identification credential that provides access to borrowable materials, digital resources, and other amenities provided by a public or private library.
```

### Passing a System Prompt

In [Chapter 3](ch03-making-decisions.md), we mentioned what happened when we first asked the AI to explain the notice to a kid without setting a length. Both `**` and emoji got mixed into the answer. To fix that, we need a way to give the AI directions along with the question. Let's add one more parameter to `ask_ai()`:

```python
def ask_ai(prompt: str, system: str | None = None) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        instructions=system,
        reasoning={"effort": "none"},
    )
    return response.output_text
```

The new line is `instructions=system`. `instructions` is the parameter that gives the AI directions to follow when it answers, such as what tone to use or what format to answer in. Directions like these are usually called a **system prompt**. In this book, we'll also call them **instructions** for short.

The new parameter's hint is `system: str | None = None`. It means "the instructions are a string or `None`, and the default is `None`." Because of the default, every call you've already written still works. If you call the function without instructions, it sends `instructions=None`, which is the same as giving no instructions.

This time, let's use a system prompt to set the format.

```python
notice = "Most items can be borrowed for 21 days. "
notice += "You can renew most items twice online, "
notice += "unless someone else has placed a hold on them."

system = "You work at a library help desk. Use plain text and short sentences."
print(ask_ai("Explain this notice to a 10-year-old: " + notice, system))
```

```
Hey there! Here is what the sign means:
Most books stay with you for three weeks. That is twenty-one days.
You can ask to keep your books after they are due. You have two chances to do that online. Just make sure no one else wants them first.
```

Following "Use plain text and short sentences," it answered in short sentences, with no formatting symbols or emoji. The notice was long, so we built it across three lines with `+=`, which joins strings the same way `total += page_count` added numbers in [Chapter 4](ch04-lists-and-loops.md). Put the question (what to do) in `prompt` and the way to answer (how to do it) in `system`. Then you can change one without touching the other.

### Building Functions on Top of Functions

Now that you have `ask_ai()`, you can write functions that use it. Turn the staff pick card from [Chapter 2](ch02-values-and-variables.md) into a function.

```python
def staff_pick(title: str, genre: str) -> str:
    prompt = f"Write a two-sentence staff pick card for {title}, "
    prompt += f"a {genre} book."
    return ask_ai(prompt, "Use plain text. No emoji.")

print(staff_pick("Matilda", "children's"))
```

`staff_pick()` gets type hints too, and builds its prompt with `+=` again.

When we tested this, we ran the cell twice and got two quite different answers:

```
This magical story about a tiny girl who becomes famous by inventing imaginary friends will captivate any young reader. Perfect for bedtime or morning time, Matilda teaches kids the joy of believing in their own power to create wonder.
```

```
Matilda by Roald Dahl is a magical tale of a brilliant young girl who defies authority with her immense powers of reading. This unforgettable story proves that intelligence and imagination can overcome any obstacle in life.
```

Both answers follow the system prompt: plain text, no emoji. But the first one gets the story wrong. *Matilda* isn't about a girl who gets famous by inventing imaginary friends. The second one is more accurate. You can fix the format with instructions, but you can't fix facts the model doesn't know. And even with the same question, how accurate the answer is changes from run to run.

Now `staff_pick()` makes a card from two words. What happens inside is hidden behind `ask_ai()`. That's what functions do. They hide complicated work behind a single name, so you can think about a big program as a set of small pieces.

> **Checkpoint.** [Chapter 6](ch06-functions.md) is a turning point. From here on, nearly every example calls `ask_ai()` or something built on it. Before you move on, check that you can do three things. Write a function with parameters, a default value, and a `return`. Say what `-> str | None` tells you about a function. Call `ask_ai()` with a question and, as a second argument, a system prompt. If one of these still feels shaky, reread that section and try the matching exercise first. The next chapters will lean on all three.

## Summary

- You define a function with `def` and call it by putting parentheses after its name. Defining it doesn't make anything happen.
- A function takes values through parameters and hands back a result with `return`. Without `return`, it hands back `None`. `print` is for people, and `return` is for the program.
- With a default value, you can leave an argument out. Keyword arguments are passed by name, in any order. `*args` means "takes any number of arguments."
- A variable made inside a function can't be seen outside it. Take values in as parameters and hand results back with `return`.
- A type hint is built-in documentation that says what goes in and what comes out. `str | None` means "a string or None." Check for `None` with `is None`.
- `ask_ai(prompt, system)` is a function that wraps the AI call. The system prompt goes in through `instructions`. Instructions can fix the format, but they can't fix facts the model doesn't know.

## Exercises

1. **A can_renew() function.** ★☆☆ Turn the renewal rule from [Chapter 3](ch03-making-decisions.md) (up to two renewals, and only with no hold) into a function. It takes the number of renewals used and whether there's a hold, and returns `True` if the item can be renewed and `False` if it can't. Add type hints, and call it with three different cases to check the results.

2. **A format_event() function.** ★☆☆ Write a function (with type hints) that takes one event dictionary from [Chapter 5](ch05-dictionaries-and-data-structures.md), such as `{"name": "Story Time", "day": "Wednesday", "time": "10:30"}` (keys `"name"`, `"day"`, and `"time"`), and returns a string like `"Story Time: Wednesday at 10:30"`. Then make a list of two or three event dictionaries (or reuse the one from [Chapter 5](ch05-dictionaries-and-data-structures.md)), loop over it, and print each event, one per line, with this function.

3. **An explainer that lets you pick the reader.** ★★☆ Write `explain_notice()`, which takes a notice and a reader and returns a one-sentence explanation for that reader. The reader's default is `"a busy adult"`. Use `ask_ai()` inside it, and try a system prompt that tells the AI to use only the facts in the notice. Test it with the study room notice (up to 6 people, book online for up to 2 hours a day). Compare the answers for the default reader and for a child, and check whether anything that isn't in the notice crept in.
