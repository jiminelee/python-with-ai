# Chapter 2: Values and Variables

Every week, a new "Staff pick" card goes up on the Willow Creek Library bulletin board. It's a small card where a librarian recommends a book in two sentences. Write a few of these and you'll notice something. The title and the author change, but the rest of the card is pretty much the same every time.

What if you could swap in only the parts that change and let the computer fill in the rest? That's what this chapter is about. And at the end of it, you'll have the AI write the card for you.

Here's what you'll learn:

- How to show values on the screen with `print()`
- How to do math, and how numbers differ from text
- How to store values in variables and build sentences with f-strings
- How to take input with `input()` and turn it into a prompt for the AI

The examples for this chapter are in `companion/ch02/ch02.ipynb`. In VS Code, choose **File** > **Open Folder** to open `companion/ch02` (or open the parent `companion` folder once to switch between chapters), then click `ch02.ipynb`. Pick a kernel and run the cells from the top. The two **Setup** cells at the top are the same library install cell and settings cell you saw in [Chapter 1](ch01-running-ai-on-your-computer.md). (Because you already installed `openai`, the first Setup cell will print `Requirement already satisfied`—that's normal.)

> **When you reopen a notebook:** If you close and reopen VS Code, or restart the kernel, everything the earlier cells created (your variables) is gone. So if you get a `NameError` (an error saying a name isn't defined, which you'll meet in [Section 2.3](ch02-values-and-variables.md#s2-3)), run the Setup cells at the top again. If a cell that calls the AI stops with "Connection error," make sure Ollama is running ([Section 1.8](ch01-running-ai-on-your-computer.md#s1-8)). This applies to every notebook in Chapters 2 through 9.

## 2.1 Your First Output with print() {#s2-1}

To see what the computer did, you need it to show you the result. That's what `print()` does.

```python
print("Welcome to Willow Creek Library!")
```

Run it, and this appears below the cell:

```
Welcome to Willow Creek Library!
```

A command like `print`, which you call by putting parentheses after its name, is called a **function**. The function takes whatever you put inside the parentheses and does its job with it. For `print()`, that job is showing the value on the screen. You'll write your own functions in [Chapter 6](ch06-functions.md). For now, think of `print()` as "the command that shows whatever's in the parentheses."

Text inside quotation marks comes out exactly as written. The quotation marks are how you tell Python where a piece of text starts and where it ends.

One `print()` can show several values at once. Separate them with commas, and they'll appear on the screen with a space between each one.

```python
print("Willow Creek Library")
print("Pages in this book:", 320)
print("Shelf", 7, "Row", 3)
```

```
Willow Creek Library
Pages in this book: 320
Shelf 7 Row 3
```

Numbers like `320` and `7` don't have quotation marks. You'll see why that matters in Sections 2.2 and 2.4.

### Red Text Is Okay

Now let's make a mistake on purpose. In the notebook, cells marked **(error on purpose)** are built to fail. This one is missing its closing quotation mark.

```python
print("Welcome to Willow Creek Library!)
```

Run it, and you'll get a message that ends like this:

```
    print("Welcome to Willow Creek Library!)
          ^
SyntaxError: unterminated string literal (detected at line 1)
```

This is an **error message**. It can look scary at first, but an error message isn't a verdict that you failed. It's a hint.

Start reading from the last line. `SyntaxError` means the code breaks Python's grammar rules. `unterminated string literal` means a piece of text never ended. In other words, the closing quotation mark is missing. The `^` points to where the problem starts.

Add the closing quotation mark, run the cell again, and it works. You'll run into plenty of errors from here on. Each time, get in the habit of reading the last line first. [Chapter 8](ch08-errors-and-modules.md) goes into reading error messages in more detail.

## 2.2 Numbers and Math {#s2-2}

Let's do some math. Put a calculation in a cell, wrap it in `print()` to see the result, and Python works like a calculator.

```python
print(320 + 25)
print(320 - 25)
print(25 * 7)
print(320 / 25)
```

```
345
295
175
12.8
```

That's addition `+`, subtraction `-`, multiplication `*`, and division `/`. Watch out for multiplication. It's `*`, not `x`.

### Quotient and Remainder

Say you're reading a 320-page book, 25 pages a day. How many days will it take? `320 / 25` gives you 12.8, which doesn't tell you right away how many full days you'll read or how many pages will be left for the last day. Two operations help with that:

```python
print(320 // 25)  # how many full days of reading
print(320 % 25)   # pages left for the last day
```

```
12
20
```

- `//` gives you the **quotient**. You'll have 12 days where you read the full 25 pages.
- `%` gives you the **remainder**. After those 12 days, 20 pages are left, and you finish them on day 13.

You'll use these two more often than you might think. They come up whenever you split things into groups or line things up in rows.

### Order of Operations

Python does math in the same order you learned in school. Multiplication and division come before addition and subtraction, and anything in parentheses comes first. `**` means "to the power of."

```python
print(2 + 3 * 4)
print((2 + 3) * 4)
print(2 ** 10)
```

```
14
20
1024
```

`2 + 3 * 4` is 14, because the multiplication happens first. `(2 + 3) * 4` is 20, because the parentheses go first. `2 ** 10` is 2 multiplied by itself ten times, which is 1024. If you're ever unsure about the order, add parentheses. They make the order clear to anyone reading your code, too.

### Values Come in Types

`320` and `12.8` are both numbers, but Python treats them as different kinds of values. The kind of a value is called its **type**, and you can check it with the `type()` function.

```python
print(type(320))
print(type(12.8))
print(type("320"))
```

```
<class 'int'>
<class 'float'>
<class 'str'>
```

Ignore `<class ...>` for now—the word inside the quotes is the type. Notice the nested parentheses in `print(type(320))`: Python runs the inner call (`type(320)`) first, then passes its result to `print()`.

- `int` is short for **integer**, a whole number with no decimal point, like 320.
- `float` is short for **floating-point number**, a number with a decimal point, like 12.8. Division with `/` always gives you a float, even when the numbers divide evenly (for example, `10 / 2` gives `5.0`).
- `str` is short for **string**, which is text inside quotation marks. The `"320"` on the last line looks like a number, but it's in quotation marks, so it's a string.

For now, remember this much: 320 is text if it has quotation marks and a number if it doesn't. That difference starts to matter in Sections 2.4 and 2.5.

## 2.3 Variables {#s2-3}

In the calculations above, we typed 320 and 25 over and over. If the book changes, you'd have to hunt down every one of those numbers and fix it. You can avoid that by giving a value a name and using the name instead. A value with a name is called a **variable**.

```python
total_pages = 320
pages_per_day = 25

full_days = total_pages // pages_per_day
pages_left = total_pages % pages_per_day

print("Full days:", full_days)
print("Pages on the last day:", pages_left)
```

```
Full days: 12
Pages on the last day: 20
```

`total_pages = 320` means "put the name tag `total_pages` on the value 320." From then on, whenever you write `total_pages`, Python uses 320 in its place.

This `=` doesn't mean "equals" the way it does in math, and that trips up a lot of people. In Python, `=` is an instruction: "work out the value on the right, then attach the name on the left to it." So `full_days = total_pages // pages_per_day` does the math on the right first, then attaches the name `full_days` to the result, 12.

```mermaid
flowchart LR
    tp(["total_pages"]) --> v320["320"]
    ppd(["pages_per_day"]) --> v25["25"]
    fd(["full_days"]) --> v12["12"]
```
*Figure 2-1: A variable is a name tag on a value. The `total_pages` tag is on 320, the `pages_per_day` tag is on 25, and the `full_days` tag is on 12.*

### Changing a Value

You can move a name tag to a different value. If you decide to read 40 pages a day instead, here's what you do:

```python
pages_per_day = 40
full_days = total_pages // pages_per_day
print("Full days:", full_days)
```

```
Full days: 8
```

`pages_per_day` now points to 40. The calculation stayed the same. Only the value changed. That's the biggest reason to use variables.

You do need the line that works out `full_days` again, though. The `full_days` tag is still on the old result, 12, the number Python worked out back then. Changing `pages_per_day` doesn't make Python redo that calculation on its own.

You can also update a variable using its own current value, such as `pages_per_day = pages_per_day + 5`. Python works out the right side first, then moves the name tag onto the new result.

### Naming Variables

Variable names follow a few rules:

- You can use letters, digits, and underscores (`_`), but a name can't start with a digit. `pages2` works, but `2pages` doesn't.
- Uppercase and lowercase letters count as different. `Pages` and `pages` are two separate variables.
- When a name has several words, write them in lowercase and join them with underscores, like `total_pages`. This style is called **snake case**, and most Python programmers use it.
- Don't use words that already have a meaning in Python, such as `if`, `for`, or `print`.

Long names are fine, so pick names that say what they mean. A month from now, you'll be glad you wrote `pages_per_day` instead of `p`.

You might remember `AI_MODEL` from the settings cell in [Chapter 1](ch01-running-ai-on-your-computer.md). A name written in all capital letters like that is a common way to mark a setting that stays the same while the program runs. That's a convention, not a rule.

### Using a Name That Doesn't Exist

What happens if you use a name you never created? This next cell is also **(error on purpose)**.

```python
print(pages_per_week)
```

```
NameError: name 'pages_per_week' is not defined
```

`NameError` means "there's no such name." You'll see it when you've made a typo, or when you haven't yet run the cell that creates the variable. Remember the advice in [Section 1.8](ch01-running-ai-on-your-computer.md#s1-8) to run the settings cell first? That was about avoiding exactly this error.

## 2.4 Strings and f-strings {#s2-4}

Now let's get to the goal of this chapter: the words on the staff pick card. First, you need to know a little more about strings.

```python
title = "Pride and Prejudice"
author = 'Jane Austen'

print(title + " by " + author)
print(len(title))
```

```
Pride and Prejudice by Jane Austen
19
```

- You can wrap a string in double quotes (`"`) or single quotes (`'`). The opening and closing marks have to match. This book mostly uses double quotes. Double quotes also let you include apostrophes like `"It's a classic"` without breaking the string.
- Joining strings with `+` makes them into one string. You have to put in the spaces yourself, as in `" by "`. You can also update a string variable with itself, like `note = note + " More text."`.
- `len()` tells you the length of a string, meaning how many characters it has. Spaces count as characters too.

### You Can't Join a String and a Number Directly

Now let's try adding a number to a string. This cell is **(error on purpose)**.

```python
print("Pages: " + 432)
```

```
TypeError: can only concatenate str (not "int") to str
```

`TypeError` means the types don't fit together. In plain words, the message says "you can only join a string (str) to another string, not to an integer (int)." This is the type difference from [Section 2.2](ch02-values-and-variables.md#s2-2) causing trouble.

To fix it, change the type of one side. `str()` turns a value into a string, and `int()` turns a value into an integer. (There's also `float()` for decimal numbers.)

```python
print("Pages: " + str(432))
print(int("432") + 1)
```

```
Pages: 432
433
```

`str(432)` turns the number 432 into the string `"432"`. `int("432")` goes the other way. It turns the string into a number, so you can add 1 to it.

### Building Sentences with f-strings

You can build sentences with `+` and `str()`, but once there are a lot of pieces, the quotation marks and plus signs get tangled up. That's when you reach for an **f-string**. Put an `f` in front of the opening quotation mark, and write any variable you want to include inside curly braces `{}`.

```python
pages = 432
card = f"Staff pick: {title} by {author}. {pages} pages."
print(card)
print(f"At 25 pages a day, that's {pages // 25} full days.")
```

```
Staff pick: Pride and Prejudice by Jane Austen. 432 pages.
At 25 pages a day, that's 17 full days.
```

An f-string replaces each variable in curly braces with its value. It turns numbers into text for you, too, so you don't need `str()`. And as the second line shows, you can even do math inside the braces.

That answers the question from the start of the chapter. You write the card's pattern once as an f-string. Then you change `title`, `author`, and `pages`, and out comes a new card.

> **What if you forget the f?** Leave off the `f` in front of the quotation mark, and you won't get an error. Instead, `{title}` shows up on the screen exactly as typed. If you see curly braces in your output, check for the `f` first. It's a very common slip.

## 2.5 Getting Input with input() {#s2-5}

So far, we've typed values straight into the code. Instead of editing the code every time the book title changes, it would be handier to ask for it when the code runs. `input()` is a function that gets whatever the user types.

```python
answer = input("Type a number: ")
print(type(answer))
```

When you run this cell, an input box appears at the top of the VS Code window. Type a number and press Enter.

![Figure 2-2: The `input()` box at the top of the VS Code window.](assets/ch02/fig2-2-input-box.png)\
*Figure 2-2: The `input()` box at the top of the VS Code window.*

```
Type a number: 320
<class 'str'>
```

The text in the parentheses is the message shown in the input box. Now look at the result. You typed the number 320, but its type is `str`. Whatever you type, `input()` always gives you back a string. This is one of the spots where beginners stumble most often.

So if you want to do math with what someone types, you have to convert it with `int()`. Let's change the reading plan from [Section 2.3](ch02-values-and-variables.md#s2-3) so it asks for the numbers:

```python
title = input("Book title: ")
total_pages = int(input("Total pages: "))
pages_per_day = int(input("Pages per day: "))

full_days = total_pages // pages_per_day
pages_left = total_pages % pages_per_day

print(f"To finish {title}, read for {full_days} full days,")
print(f"then {pages_left} pages on the last day.")
```

```
Book title: Pride and Prejudice
Total pages: 432
Pages per day: 25
To finish Pride and Prejudice, read for 17 full days,
then 7 pages on the last day.
```

Python runs `int(input("Total pages: "))` from the inside out. First, `input()` gets what you typed as a string. Then the `int()` around it turns that into an integer. The book title isn't used in any math, so it stays a string. (If the total divides evenly, you'll see `0 pages on the last day`—you'll learn how to handle cases like that with `if` in [Chapter 3](ch03-making-decisions.md).)

If you type something that isn't a number, like `abc`, where a number should go, `int()` can't convert it and you'll get a `ValueError`. You'll learn how to handle input like that in [Chapter 8](ch08-errors-and-modules.md). For now, when the code asks for a number, give it a number.

## 2.6 AI Practice: A Staff Pick Card {#s2-6}

Let's put everything together and ask the AI to write a staff pick card. The text you send to an AI is called a **prompt**. This time, you'll build the prompt from a book title and a genre that you type in.

```python
title = input("Book title: ")
genre = input("Genre: ")

prompt = f"Write a two-sentence staff pick card for {title}, a {genre} book."
print(prompt)
```

```
Book title: Pride and Prejudice
Genre: romance
Write a two-sentence staff pick card for Pride and Prejudice, a romance book.
```

Make a habit of printing the prompt before you send it. That way you see exactly what's going to the AI.

Now bring back the AI call cell from [Chapter 1](ch01-running-ai-on-your-computer.md). Only one line is different. In [Chapter 1](ch01-running-ai-on-your-computer.md), you typed the question in quotation marks right after `input=`. This time, you put in the variable you made, `prompt`. (Here `input=` is a setting name for the AI call, not the `input()` function from [Section 2.5](ch02-values-and-variables.md#s2-5).)

```python
from openai import OpenAI

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)

response = client.responses.create(
    model=AI_MODEL,
    input=prompt,
    reasoning={"effort": "none"},  # answer right away, no long "thinking"
)
print(response.output_text)
```

You don't need to understand the other lines in this cell yet. As [Chapter 1](ch01-running-ai-on-your-computer.md) mentioned, you'll read the AI call in [Chapter 6](ch06-functions.md) and the rest by the end of Part 1. Run the cell, and after a few seconds you'll get the card. Here's the answer from when this book was tested:

```
In this timeless tale of love and misunderstanding, follow the spirited
Elizabeth Bennet and her proud cousin Darcy as their worlds collide at one
of society's most exclusive balls. Through witty banter and gradual
revelation, watch how two unlikely hearts overcome class differences to
find perfect understanding in a story that remains as relevant today as it
was when first published.
```

It sounds good, but anyone who's read the novel will spot the mistake. Darcy isn't Elizabeth's cousin. As you saw in [Chapter 1](ch01-running-ai-on-your-computer.md), small models tend to fill gaps with things that sound right. Before a card goes up on the board, a person needs to read it.

Your answer will be different. Run the two cells again and get cards for other books and genres. You can also ask for several cards for the same book and keep the one you like best.

### What Did You Make?

The one f-string you wrote is a small **prompt template**. You keep the pattern of the prompt the same and fill in only the parts that change. Most real AI services are built this way. Library Q&A, which you'll finish in [Chapter 17](ch17-final-project.md), does it too. It fills a template with the user's question and the parts of the guide it found, then sends that to the AI.

## Summary

- `print()` shows the value in its parentheses on the screen. Read error messages starting from the last line.
- Numbers come as integers (`int`) and floats (`float`). `//` gives the quotient, and `%` gives the remainder.
- A variable is a name tag on a value. `=` doesn't mean "equals." It means "attach the name on the left to the value on the right."
- You can't join a string (`str`) and a number with `+` directly. Convert one with `str()` or `int()`, or use an f-string.
- `input()` always gives you a string. To do math with it, convert it with `int()`.
- You can build a prompt with an f-string, too. Keeping the pattern fixed and filling in only the parts that change is called a prompt template.

## Exercises

1. **Can you finish it before it's due?** ★☆☆ At Willow Creek Library, you can borrow most books for 21 days. Work out how many full days it takes to read a 500-page book at 22 pages a day and how many pages are left over, and print that along with the loan period. Use the variables `loan_days`, `total_pages`, and `pages_per_day`. (Compare the numbers yourself for now—in [Chapter 3](ch03-making-decisions.md), you'll have Python decide for you.)

2. **A welcome message for new members.** ★☆☆ Ask for a name and a favorite genre, and print two lines like these:

   ```
   Welcome to Willow Creek Library, Sam!
   Ask us about our mystery shelf.
   ```

3. **Same book, different readers.** ★☆☆ Replace the genre with the reader's age in the prompt from [Section 2.6](ch02-values-and-variables.md#s2-6) (or keep both). Ask for a book title and an age, build the prompt, and send it to the AI. Get one card for an 8-year-old and one for a 30-year-old, using the same book, and compare how the wording changes. (Hint: if the prompt gets long, you can build it over two lines, like `prompt = prompt + f"..."`.)
