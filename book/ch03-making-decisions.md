# Chapter 3: Making Decisions

A member walks up to the front desk at the Willow Creek Library, holding a book. "Can I renew this?" The librarian checks two things: how many times it's already been renewed, and whether someone else has put a **hold** on it, meaning they've asked to borrow it next. The answer depends on what turns up.

The code you wrote in [Chapter 2](ch02-values-and-variables.md) did the same thing every time it ran. Now you'll write code that checks the situation and does different things depending on what it finds. It's how you put the librarian's "if this, then that" into code.

Here's what you'll learn:

- What `True` and `False` are, and how to compare values
- How to combine conditions with `and`, `or`, and `not`
- How to run different code in different situations with `if`, `elif`, and `else`
- How to pick one of two values in a single line
- How indentation groups lines of code into blocks

The examples for this chapter are in `companion/ch03/ch03.ipynb`. Run the two **Setup** cells at the top first.

## 3.1 True or False {#s3-1}

Before code can act differently depending on a condition, it has to know whether the condition holds. In Python, "yes, that's right" is `True`, and "no, it isn't" is `False`.

```python
print(3 < 5)
print(5 < 3)
print(type(True))
```

```
True
False
<class 'bool'>
```

`3 < 5` is right, so it's `True`. `5 < 3` is wrong, so it's `False`.

`True` and `False` have no quotation marks. They aren't strings. They're values of their own type, called **Boolean** (or **bool** for short). There are only two Boolean values, `True` and `False`, and they always start with a capital letter.

### Comparing Values

Python has six operators for comparing two values:

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `==` | is equal to | `21 == 21` | `True` |
| `!=` | is not equal to | `21 != 21` | `False` |
| `<` | is less than | `20 < 21` | `True` |
| `>` | is greater than | `20 > 21` | `False` |
| `<=` | is less than or equal to | `21 <= 21` | `True` |
| `>=` | is greater than or equal to | `22 >= 21` | `True` |

"Is equal to" is `==`, not `=`. As you saw in [Chapter 2](ch02-values-and-variables.md), a single `=` is the instruction to put a name tag on a value. Even people who've programmed for years mix these two up now and then.

At the Willow Creek Library, you can borrow most items for 21 days. What if it's been 25 days since you checked out a book?

```python
loan_days = 21
days_borrowed = 25

print(days_borrowed > loan_days)
print(days_borrowed == loan_days)
print(days_borrowed != loan_days)
```

```
True
False
True
```

Have you had the book longer than the loan period? `True`. Exactly as long? `False`. And `!=` says `True`, because the two lengths are different.

A comparison always gives you either `True` or `False`.

You can compare strings with `==` too. Keep in mind that Python treats uppercase and lowercase letters as different characters.

```python
mode = "summarize"

print(mode == "summarize")
print(mode == "Summarize")
```

```
True
False
```

To you, `"summarize"` and `"Summarize"` are the same word. To Python, they're two different strings. This comes back to bite us in [Section 3.4](ch03-making-decisions.md#s3-4).

### Combining Conditions: and, or, not

Often there's more than one condition to check. Before the librarian can approve a renewal, both conditions have to be true: you have renewals left, and there's no hold on the book. To combine conditions like that, you use **logical operators**.

```python
print(True and False)
print(True or False)
print(not True)
```

```
False
True
False
```

- `and` is `True` only when both sides are `True`.
- `or` is `True` when at least one side is `True`.
- `not` flips a value to its opposite. `not True` is `False`.

Now let's write the renewal rule in code. At the Willow Creek Library, you can renew most items twice online, but you can't renew an item that someone else has placed a hold on.

```python
renewals_used = 1
has_hold = False

can_renew = renewals_used < 2 and not has_hold
print(can_renew)
```

```
True
```

`renewals_used < 2` means "you haven't used up both renewals," and `not has_hold` means "there's no hold." Python checks comparisons like `<` first, then `not`, then `and`, and `or` last—and you can always add parentheses when you want to make the order clear. Since they're joined with `and`, both have to be true for you to renew. Change it to `has_hold = True` and run the cell again, and the result turns into `False`. Try it.

It helps to start the name of a Boolean variable with `has_`, `is_`, or `can_`, like `has_hold`. Then a line like `if has_hold:` (which you'll see in a moment) reads almost like plain English.

## 3.2 if, elif, and else {#s3-2}

Now let's use `True` and `False` to send your code down different paths.

### if: Run It Only When It's True

```python
renewals_used = 1

if renewals_used < 2:
    print("You can renew this book.")
print("Thanks for using Willow Creek Library.")
```

```
You can renew this book.
Thanks for using Willow Creek Library.
```

If the condition after `if` is `True`, Python runs the indented line below it. If it's `False`, Python skips the indented line. The last line isn't indented, so it always runs, whatever the condition is.

Change it to `renewals_used = 2` and run it again. The first line disappears, and only the thank-you is left.

Don't forget the colon (`:`) at the end of the `if` line. The colon says "the code that belongs to this condition starts here."

### else: What to Do Otherwise

If there's something else to do when the condition is false, use `else`:

```python
renewals_used = 1
has_hold = True

if renewals_used < 2 and not has_hold:
    print("You can renew this book.")
else:
    print("Sorry, you can't renew this book right now.")
```

```
Sorry, you can't renew this book right now.
```

There are renewals left, but there's a hold, so the whole condition is `False`. Python skipped the line under `if` and ran the line under `else` instead. Out of `if` and `else`, exactly one always runs.

### elif: When There Are Three or More Paths

Let's write code that tells you where a loan stands. There are three possibilities: the book isn't due yet, it's due today, or it's overdue. For cases like this, you use `elif`, which is short for "else if."

```python
loan_days = 21
days_borrowed = int(input("Days since you borrowed the book: "))

if days_borrowed < loan_days:
    days_left = loan_days - days_borrowed
    print(f"Due in {days_left} days.")
elif days_borrowed == loan_days:
    print("Due today.")
else:
    days_late = days_borrowed - loan_days
    print(f"{days_late} days late. Please return it soon.")
```

When it asks how many days it's been, type `25`:

```
Days since you borrowed the book: 25
4 days late. Please return it soon.
```

Python checks the conditions in order from the top. As soon as it finds one that's `True`, it runs that block and skips everything else.

```mermaid
flowchart TD
    start(["days_borrowed"]) --> q1{"days_borrowed < loan_days?"}
    q1 -- "True" --> a1["Due in days_left days."]
    q1 -- "False" --> q2{"days_borrowed == loan_days?"}
    q2 -- "True" --> a2["Due today."]
    q2 -- "False" --> a3["days_late days late."]
    a1 --> done(["next line after the if statement"])
    a2 --> done
    a3 --> done
```
*Figure 3-1: How if, elif, and else flow. Python checks the conditions from the top, runs only the first path that matches, and then moves on to the line after the if statement.*

25 isn't less than 21, so the first condition is `False`. It isn't equal to 21 either, so the second is `False` too. That leaves `else`.

Try `15` and `21` as well, so you see all three paths.

You can have as many `elif`s as you like, and `else` is optional. Still, an `else` is reassuring. It makes sure you've handled every case that none of the conditions caught.

### One = Versus Two

The next cell is **(error on purpose)**. It uses `=` in the condition instead of `==`.

```python
if days_borrowed = 21:
    print("Due today.")
```

```
    if days_borrowed = 21:
       ^
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```

The error message helpfully asks, "Did you mean `==`?" (`:=` is something this book doesn't cover, so you can ignore it.) Newer versions of Python often suggest a fix like this for common mistakes. That's one more reason to read the last line of an error message all the way to the end.

### Empty Means False

What comes after `if` doesn't have to be `True` or `False`. Python can take other values and treat each one as either true or false. You can see how a value gets treated with the `bool()` function:

```python
print(bool("Dune"), bool(""))
print(bool(25), bool(0))
```

```
True False
True False
```

There's one rule: if it's empty or zero, it counts as false, and anything else counts as true. A string with even one character in it is true, and the empty string `""` is false. (Even `"False"` or `"0"` counts as true, because they're non-empty strings.) For numbers, only `0` (and `0.0`) is false.

Thanks to this rule, you can write "if the input isn't empty" in a short way:

```python
title = ""

if title:
    print("Searching the catalog for", title)
else:
    print("Please type a title first.")
```

```
Please type a title first.
```

`if title:` means "if there's something in `title`." Writing `if title != "":` does the same thing, but Python programmers use the short version much more often. Lists in [Chapter 4](ch04-lists-and-loops.md), dictionaries in [Chapter 5](ch05-dictionaries-and-data-structures.md), and `None` in [Chapter 6](ch06-functions.md) follow the same rule: empty means false. You'll see lines like `if not question:` throughout the rest of the book.

### A One-Line Choice

Sometimes an `if` and an `else` exist only to pick one of two values. Python has a short form for that. You'll see it in later chapters, so it's worth recognizing now.

```python
copies = 2
status = "Available" if copies > 0 else "Checked out"
print(status)

copies = 0
status = "Available" if copies > 0 else "Checked out"
print(status)
```

```
Available
Checked out
```

The line `status = "Available" if copies > 0 else "Checked out"` reads almost like English: "status is `"Available"` if there are copies, and `"Checked out"` otherwise." It does the same job as a four-line `if`/`else`. Use it only when you're picking between two simple values. For anything longer, the full `if` is easier to read.

## 3.3 Indentation and Code Blocks {#s3-3}

So far, we've been calling the lines under an `if` "indented lines." A group of lines indented to the same depth is called a **code block**. Python looks at the indentation to tell where the code that belongs to an `if` starts and where it ends.

Many programming languages group code blocks with curly braces `{ }`. In Python, the indentation itself is part of the grammar. Get it wrong, and your program behaves differently or doesn't run at all. The upside is that Python code looks about the same no matter who wrote it, which makes it easier to read.

The standard indentation is four spaces. In VS Code, when you type the colon at the end of an `if` line and press Enter, the next line is indented four spaces for you. When the block is over, press Backspace to remove the indentation and keep writing.

What happens if you forget to indent? This cell is **(error on purpose)**.

```python
if renewals_used < 2:
print("You can renew this book.")
```

```
    print("You can renew this book.")
    ^
IndentationError: expected an indented block after 'if' statement on line 1
```

`IndentationError` means something's wrong with the indentation. The message tells you exactly what: an indented block should have come after the `if` on line 1.

### An if Inside an if

You can put another `if` inside a code block. This is called **nesting**. Let's check the renewals first, and check for a hold only if there are renewals left.

```python
renewals_used = 1
has_hold = True

if renewals_used < 2:
    if has_hold:
        print("Someone is waiting for this book.")
    else:
        print("You can renew this book.")
else:
    print("You've used both renewals.")
```

```
Someone is waiting for this book.
```

The inner `if` is indented one more step, to eight spaces. How deep a line is indented tells you which part of the code it belongs to. The outer `else` sits at the same depth as the outer `if`, so the two go together.

Compare this with the `and` version from [Section 3.2](ch03-making-decisions.md#s3-2). With `and`, all you learn is "you can't renew." With nesting, you can give a different message depending on the reason.

But once nesting goes three or four levels deep, it gets hard to read. When that happens, see whether you can flatten it out with `elif`. That's exactly what Exercise 2 asks you to do.

## 3.4 AI Practice: Three Ways to Read a Notice {#s3-4}

Now let's use an if statement to choose the instruction we send to the AI. The AI will rewrite a library notice in whatever way the user picks. There are three ways:

- **summarize**: Sum it up in one sentence.
- **explain**: Explain it to a 10-year-old in three sentences.
- **translate**: Translate it into Spanish.

First, let's set up the notice. It's too long for one line, so we build it up with `+`, as you saw in [Section 2.4](ch02-values-and-variables.md#s2-4).

```python
notice = "Most items can be borrowed for 21 days. "
notice = notice + "You can renew most items twice online, "
notice = notice + "unless someone else has placed a hold on them."
print(notice)
```

```
Most items can be borrowed for 21 days. You can renew most items twice online, unless someone else has placed a hold on them.
```

The next cell is the heart of this practice. The `instruction` changes depending on the mode you type.

```python
mode = input("Mode (summarize, explain, or translate): ")

if mode == "summarize":
    instruction = "Summarize this library notice in one short sentence."
elif mode == "explain":
    instruction = "Explain this library notice to a 10-year-old "
    instruction = instruction + "in three short sentences."
elif mode == "translate":
    instruction = "Translate this library notice into Spanish."
else:
    print("I don't know that mode, so I'll summarize.")
    instruction = "Summarize this library notice in one short sentence."

prompt = f"{instruction} Notice: {notice}"
print(prompt)
```

Type `explain`, and you'll see this:

```
Mode (summarize, explain, or translate): explain
Explain this library notice to a 10-year-old in three short sentences. Notice: Most items can be borrowed for 21 days. You can renew most items twice online, unless someone else has placed a hold on them.
```

Whichever path the code takes, it ends by joining `instruction` and the notice into `prompt`. That means the next cell doesn't need to know which mode you picked. It's the AI call cell from [Chapter 2](ch02-values-and-variables.md), without a single character changed.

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

Here's the answer from when the book was tested:

```
Most books and materials you borrow can stay at the library for 21 days. You are allowed to ask to keep them for another two weeks online, as long as no one else wants them yet. If someone else has already put the book down, they might have to come back later to get it.
```

The words got simpler, the way you'd talk to a kid, but mistakes crept in right away. Even the first sentence gets borrowing backward—books you borrow don't "stay at the library" for 21 days. "Another two weeks" appears nowhere in the notice either, so the model filled in something that sounded right. And the last sentence garbles what a hold is, so it doesn't make sense.

Notice the "in three short sentences" at the end of the instruction, too. When we first built this example, we sent only "Explain this library notice to a 10-year-old." The model wrote a long piece with headings, bullet lists, and even emoji. Symbols like `**`, which mean bold text, showed up on the screen as-is.

The model adds formatting like this to look nice in a chat window, but `print()` prints the symbols exactly as they are. That's why every AI example in this book says how long the answer should be or what shape it should take. You'll learn more about getting answers in the format you want in Chapters 13 and 14.

Try the other two modes as well. Here's what came back for `summarize` and `translate`:

```
Most library items can be borrowed for 21 days and renewed online up to twice, provided no one else is waiting to borrow them.
```

```
Aviso: La mayoría de los materiales pueden prestarse por un máximo de 21 días. Puede renovar la mayoría de ellos dos veces en línea, salvo que alguien haya solicitado ese mismo recurso.
```

With a clear-cut task like summarizing, even a small model stuck to what the notice said. The more open-ended the instruction, like "explain it to a kid," the more room the model has to add things.

### What If You Type a Capital Letter?

Finally, try typing `Summarize`, with a capital S:

```
Mode (summarize, explain, or translate): Summarize
I don't know that mode, so I'll summarize.
...
```

As you saw in [Section 3.1](ch03-making-decisions.md#s3-1), `"Summarize"` and `"summarize"` are different strings. All three conditions came out `False`, so the code went to `else`. Luckily, `else` makes summarizing the default, so the program keeps going and summarizes anyway. An `else` like this is a safety net that catches input you didn't expect. You'll see how to accept input whether it's uppercase or lowercase in [Chapter 7](ch07-strings-and-files.md), after you learn about string methods.

## Summary

- The Boolean (`bool`) type has only two values, `True` and `False`. Comparisons (`==`, `!=`, `<`, `>`, `<=`, `>=`) always give you a Boolean.
- "Is equal to" is `==`. A single `=` puts a name on a value.
- When `if` gets some other kind of value, it treats empty values and zero as false, and everything else as true.
- `and` is `True` when both sides are true, and `or` is `True` when at least one is. `not` flips the result.
- `if`, `elif`, and `else` check conditions from the top and run only the first block that matches.
- `a if condition else b` picks one of two values in a single line.
- Code blocks are made with indentation. The standard is four spaces, and an `if` line ends with a colon.
- You can use an if statement to choose the instruction in a prompt. The more open-ended the instruction, the more likely a small model is to add things.

## Exercises

1. **Can you finish it before it's due?** ★★☆ Finish [Chapter 2](ch02-values-and-variables.md)'s Exercise 1 with an if statement. Ask for the total number of pages and the pages per day, and work out how many days it takes to read the book. If any pages are left over for a last day, add one more day. If the days you need fit in the loan period (21 days), print "Right on time!" If not, print a message suggesting a renewal.

2. **Why can't I renew?** ★★☆ Rewrite the nested `if` from [Section 3.3](ch03-making-decisions.md#s3-3) as a single chain of `if`, `elif`, and `else`. If there's a hold, say it's because of the hold. If both renewals are used, say it's because of the limit. If neither, say the book can be renewed. What happens if both conditions are true at the same time—and which reason would you rather check first?

3. **Add a fourth mode.** ★☆☆ Add a `headline` mode to the practice in [Section 3.4](ch03-making-decisions.md#s3-4). It asks the AI to shrink the notice into a title of five words or fewer. Remember to add the new mode to the input message, too.
