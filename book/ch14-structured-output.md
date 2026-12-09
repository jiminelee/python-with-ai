# Chapter 14: Structured Output

Hundreds of comments from library users have piled up at Willow Creek Library. The librarians want to know how many are positive and how many are negative, and what people complain about most. You could have the AI read the comments one by one. But as you saw in [Chapter 13](ch13-prompts-and-conversations.md), the AI answers with a long paragraph like "This comment is negative because..." That's great for a person to read, and not so great for a program that has to count hundreds of them.

You'll learn how to get the AI's answers back as data your program can use right away. You'll spell out the shape you want the answer to take, then check with code that it came back in that shape. You'll also learn to catch answers that have the right shape but don't make sense.

Here's what you'll learn:

- Why free-form answers fall short
- How to set the shape of an answer with a JSON schema
- How to define shapes and check data against them with Pydantic
- What a model that reads images can do
- How to build a review analyzer and an information extractor

The examples for this chapter are in `companion/ch14/`. Set it up the way [Appendix F](appendix-f-chapter-setup.md) describes. In short, open the folder in VS Code, make and activate a virtual environment, and install `requirements.txt`. Then copy `.env.example` to `.env` and pick the `.venv` Python.

This chapter's `requirements.txt` adds Pydantic. Ollama needs to be running too, so you can call the AI.

## 14.1 The Trouble with Free-Form Answers {#s14-1}

Start with a single comment.

```{.python filename="s01_free_text.py"}
"""Free-form answers are hard for a program to use."""

from settings import AI_MODEL, client

review = "The study room was booked even though I reserved it."
response = client.responses.create(
    model=AI_MODEL,
    input="Is this review positive or negative? " + review,
    reasoning={"effort": "none"},
)
answer = response.output_text
print(answer)
print("---")
print("'positive' in answer:", "positive" in answer)
print("'negative' in answer:", "negative" in answer)
```

```
python s01_free_text.py
```

```
This review is **negative**.

The user states that they successfully made a reservation for a study room, yet the room was either unbooked (implying it wasn't set up as expected) or the situation contradicts their booking attempt. The use of the word "even though" highlights a failure or inconvenience caused by the establishment, indicating dissatisfaction rather than satisfaction.
---
'positive' in answer: False
'negative' in answer: True
```

The answer is right, and the program figured it out too, by checking `"negative" in answer`. But you can't rely on this approach:

- If the answer were "This isn't negative, it's positive," both words would be in it.
- If the answer used a different word, like "unfavorable," neither would be.
- Ask again, and the answer could come back in a different shape (the `temperature` from [Chapter 12](ch12-openai-compatible-api-basics.md)).

What the program needs is a single value: `"negative"`. You have to decide the shape of the answer yourself and make the AI answer in that shape and no other. An answer that comes back in a set shape like this is called **structured output**.

## 14.2 Asking for JSON with a Schema {#s14-2}

The standard way to set the shape of an answer is a **JSON schema**. It's a description, written in JSON, that says "these keys have to be there, and each value has to be this kind of thing."

The schema in the code below has curly braces nested several levels deep, so it looks complicated. Don't worry. You'll almost never have to memorize this shape or write it by hand. Pydantic, which you'll learn about in the next section, builds it for you. For now, all you need to see is that this is how you write down the shape of the answer and send it to the AI.

```{.python filename="s02_json_schema.py"}
"""Ask for JSON that follows a schema, then read it as a dictionary."""

import json

from settings import AI_MODEL, client

schema = {
    "type": "object",
    "properties": {
        "sentiment": {
            "type": "string",
            "enum": ["positive", "negative", "neutral"],
        },
        "summary": {"type": "string"},
    },
    "required": ["sentiment", "summary"],
    "additionalProperties": False,
}

response = client.responses.create(
    model=AI_MODEL,
    input="Review: The study room was booked even though I reserved it.",
    text={
        "format": {
            "type": "json_schema",
            "name": "review",
            "schema": schema,
            "strict": True,
        }
    },
    reasoning={"effort": "none"},
)

print(response.output_text)
data = json.loads(response.output_text)
print(data["sentiment"])
```

```
python s02_json_schema.py
```

```
{"sentiment": "negative", "summary": "The user is frustrated because the study room they had reserved was still booked by someone else, highlighting an inconvenience or system failure."}
negative
```

This time, you got nothing but JSON, and `json.loads()` from [Chapter 7](ch07-strings-and-files.md) turned it straight into a dictionary. Read the schema:

- `"type": "object"`: The answer is an object, which is to say, shaped like a dictionary.
- `"properties"`: Which keys there are, and what each one is. `sentiment` is a string, and it has to be one of the three values listed in `"enum"`. `summary` is a string.
- `"required"`: The keys that must be there.
- `"additionalProperties": False`: No keys other than the ones listed.

We passed this schema to `create()` through the `text=` parameter. `"strict": True` tells the server to constrain the model's output so it matches the schema's JSON structure, keys, and allowed choices (`enum`). That makes this much more reliable than putting formatting instructions in the prompt.

Still, writing a schema by hand is tedious, and one wrong curly brace breaks it. And in the end, it's still up to you to check whether the dictionary you got back really follows the schema. Pydantic is the library that solves both of these problems.

## 14.3 Defining and Checking Shapes with Pydantic {#s14-3}

**Pydantic** is a library that lets you define the shape of data as a Python class, and checks whether data fits that shape. The `openai` library uses Pydantic on the inside, too. When you looked at a whole response with `response.model_dump_json()` in [Chapter 12](ch12-openai-compatible-api-basics.md), that was a Pydantic feature.

The shapes we'll use in this chapter are gathered in `models.py`:

```{.python filename="models.py"}
"""The shapes of the answers we want from the AI."""

from typing import Literal

from pydantic import BaseModel, Field


class Review(BaseModel):
    sentiment: Literal["positive", "negative", "neutral"]
    score: int = Field(ge=1, le=5, description="1 is terrible, 5 is great")
    summary: str


class Event(BaseModel):
    name: str
    day: str
    time: str
    ages: str | None = None


class EventList(BaseModel):
    events: list[Event]
```

These look like the classes from [Chapter 9](ch09-classes.md), but there's no `__init__`. You inherit from `BaseModel` and write a type hint from [Chapter 6](ch06-functions.md) next to each attribute's name, and that's enough to define the shape. Remember how [Chapter 6](ch06-functions.md) said type hints were documentation for now, but would do real work in [Chapter 14](ch14-structured-output.md)? This is it. Pydantic reads these type hints to check data.

- `Literal["positive", "negative", "neutral"]`: Only one of these three values is allowed. It's the same as `enum` in a schema. `Literal` comes from the standard library module `typing`.
- `Field(ge=1, le=5, ...)`: An integer that's greater than or equal to 1 (`ge`) and less than or equal to 5 (`le`). `description` is a note that tells the AI what this value is.
- `str | None = None`: A string, or nothing at all. The default is `None`.
- `list[Event]`: A list of `Event`s.

### Checking by Hand

Before we call the AI, let's see how Pydantic checks data.

```{.python filename="s03_pydantic.py"}
"""Check answers against a Pydantic model."""

from pydantic import ValidationError

from models import Review
from settings import AI_MODEL, client
```

```{.python filename="s03_pydantic.py"}
def check_by_hand() -> None:
    good = Review.model_validate_json(
        '{"sentiment": "negative", "score": 2, "summary": "Room was taken."}'
    )
    print(good)
    print(good.score + 1)

    try:
        Review.model_validate_json(
            '{"sentiment": "angry", "score": 9, "summary": "Room was taken."}'
        )
    except ValidationError as error:
        print(error)
```

You'll run the complete `s03_pydantic.py` at the end of this section; here is what `check_by_hand()` prints:

```
sentiment='negative' score=2 summary='Room was taken.'
3
2 validation errors for Review
sentiment
  Input should be 'positive', 'negative' or 'neutral' [type=literal_error, input_value='angry', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/literal_error
score
  Input should be less than or equal to 5 [type=less_than_equal, input_value=9, input_type=int]
    For further information visit https://errors.pydantic.dev/2.14/v/less_than_equal
```

- `model_validate_json()` checks a JSON string and turns it into a `Review` object. Once it's an object, you can use its attributes directly, as in `good.score + 1`. There's no need to put keys in quotation marks the way you would with a dictionary, and VS Code can autocomplete the attribute names for you.
- If the data doesn't fit the shape, you get a `ValidationError`, and its message is very helpful. It tells you that `sentiment` got `'angry'` but has to be one of the three values. It tells you that `score` got 9 but has to be 5 or less. Each problem gets its own explanation.

### Handing the Shape to the AI

Now let's pass the Pydantic model straight to the AI. Use `parse()` instead of `create()`, and put the model class in `text_format=`.

```{.python filename="s03_pydantic.py"}
def first_try() -> None:
    response = client.responses.parse(
        model=AI_MODEL,
        instructions="Read the library review. Fill in every field.",
        input="The study room was booked even though I reserved it.",
        text_format=Review,
        temperature=0,
        reasoning={"effort": "none"},
    )
    review = response.output_parsed
    print(review)
    print(review.sentiment, review.score)
```

```
sentiment='negative' score=1 summary='The user encountered a frustrating situation where the study room they had successfully reserved was still occupied or unavailable upon arrival, indicating a failure in the booking system or communication between staff and the patron.'
negative 1
```

`parse()` turns the Pydantic model into a JSON schema like the one in [Section 14.2](ch14-structured-output.md#s14-2) and sends it along. Then it turns the JSON that comes back into a `Review` object and puts it in `output_parsed`. You don't have to write the schema by hand.

Notice the `temperature=0`, too. [Section 13.4](ch13-prompts-and-conversations.md#s13-4) said to lower the `temperature` for work that has to be exact. When we first wrote this example, we left it out, and the same comment got a score of 1 on one run and 4 on the next. It even labeled "Story Time was the highlight of our week!" positive and then gave it a score of 1. Once we changed it to `temperature=0`, two runs gave identical results.

### When a Small Model Breaks the Rules

Give a model a schema, and it follows the format almost all the time. But you can't promise it always will. Depending on the service and the model, detailed rules like `ge` and `le` sometimes get ignored. That's why this book checks the AI's answer once more, with our own code.

```{.python filename="s03_pydantic.py"}
def analyze_review(text: str) -> Review | None:
    try:
        response = client.responses.parse(
            model=AI_MODEL,
            instructions="Read the library review. Fill in every field.",
            input=text,
            text_format=Review,
            temperature=0,
            reasoning={"effort": "none"},
        )
        return Review.model_validate_json(response.output_text)
    except ValidationError as error:
        print("The model broke the rules:", error.error_count(), "error(s)")
        return None
```

```{.python filename="s03_pydantic.py"}
if __name__ == "__main__":
    check_by_hand()
    first_try()
    print(analyze_review("Best library in town. Five stars!"))
```

```
python s03_pydantic.py
```

```
sentiment='positive' score=5 summary='The user highly recommends the library as the best in town.'
```

(Before this last line, the file also prints what `check_by_hand()` and `first_try()` showed you above.)

Where `first_try()` trusted `response.output_parsed` directly, `analyze_review()` checks the raw JSON string (`response.output_text`) explicitly with `Review.model_validate_json()`. If the answer breaks the rules, it catches the `ValidationError`, reports how many rules were broken, and returns `None`.

The call to `parse()` is inside the `try` too, because both steps can raise the same `ValidationError`. Here's who does what:

| When | Who | What happens |
|---|---|---|
| Before the call | `parse()` | Turns the `Review` class into a JSON schema and sends it with the question |
| After the answer | `parse()` | Turns the returned JSON into a `Review` object and puts it in `output_parsed`. If the JSON doesn't fit, it raises `ValidationError` |
| After the answer | Our code | Checks the raw text (`output_text`) against `Review` again with `model_validate_json()` |

The second check looks like a repeat, and mostly it is. We keep it so the rule stays visible in our own code, whichever service or library version is doing the parsing. We keep `parse()` because writing the schema by hand would be tedious.

It's the kind of function from [Chapter 6](ch06-functions.md) that returns `None` when it can't find what it's looking for. Code that uses this function only has to check for `None`. In Exercise 3, you'll make it try again when it fails.

Let's sum up the flow so far in a picture. The Pydantic model becomes a schema that goes to the AI, and Pydantic checks the JSON the AI writes.

```mermaid
flowchart TD
    m["Pydantic model<br/>class Review"] -- "JSON schema" --> ai["AI"]
    p["prompt"] --> ai
    ai -- "JSON text" --> v{"Pydantic<br/>checks it"}
    v -- "OK" --> o["Review object<br/>review.score + 1 works"]
    v -- "breaks the rules" --> e["ValidationError"]
```
*Figure 14-1: How structured output flows. The Pydantic model becomes a schema, the AI writes JSON, and Pydantic checks it, giving back either an object or a ValidationError.*

## 14.4 [Optional] A Taste of Models That Read Images {#s14-4}

`qwen3.5:4b` can read images as well as text. Let's have it read an event poster from the library's bulletin board and give us back `Event` data, using the `Event` in `models.py` from [Section 14.3](ch14-structured-output.md#s14-3). (To keep this short demo focused on image input, it leaves out the `try`/`except ValidationError` from [Section 14.3](ch14-structured-output.md#s14-3).)

![Figure 14-2: The Book Club event poster.](assets/ch14/fig14-2-poster.png)\
*Figure 14-2: The Book Club event poster.*

```{.python filename="s04_image.py"}
"""Read an event poster (an image) and get structured data back."""

import base64

from models import Event
from settings import AI_MODEL, client

with open("data/book_club_poster.png", "rb") as file:
    image = base64.b64encode(file.read()).decode("utf-8")

response = client.responses.parse(
    model=AI_MODEL,
    input=[
        {
            "role": "user",
            "content": [
                {"type": "input_text", "text": "Read the event poster."},
                {
                    "type": "input_image",
                    "image_url": f"data:image/png;base64,{image}",
                },
            ],
        }
    ],
    text_format=Event,
    temperature=0,
    reasoning={"effort": "none"},
)
print(response.output_parsed)
```

```
python s04_image.py
```

```
name='Book Club' day='First Thursday of every month' time='6:30 PM' ages=None
```

- The image file is opened in `"rb"` (read binary) mode. An image isn't text, so you don't pass `encoding="utf-8"` as you did in [Chapter 7](ch07-strings-and-files.md).
- The image we read is turned into text with `base64`. You'll see how right below.
- The message's `content` is a list that holds text (`input_text`) and an image (`input_image`) together. This shape is the format set by OpenAI's documentation.

`base64` is new, so let's take a closer look. A request to the AI is JSON, which is text, as you saw in [Chapter 11](ch11-the-internet-and-apis.md). But an image file isn't text. It's data that records colors as numbers. To put an image in a request, you first have to turn it into text.

**base64** is a way of writing any data at all using only 64 characters: uppercase and lowercase letters, digits, `+`, and `/` (plus `=` at the end as padding). That's where the name comes from. For example, `Hi` becomes `SGk=` in base64. The receiving end turns these characters back into the original data. Python's standard library has a `base64` module that does this.

- `base64.b64encode(file.read())` turns the image into base64.
- The result isn't a Python string (`str`) yet. So we turn it into one with `.decode("utf-8")`, using the `utf-8` you saw in [Chapter 7](ch07-strings-and-files.md).
- `f"data:image/png;base64,{image}"` puts a label in front of the text that says "this is a PNG image written in base64." A string in this shape is called a **data URL**. The receiving end reads the label and turns the text back into an image.

An image turned into text is very long, which is why we don't print it with `print(image)`. If you're curious, look at only the beginning with `print(image[:60])`.

The poster doesn't say who the event is for, and the model left `ages` as `None`. That's the correct result.

But the first time we ran this without setting `temperature`, the result was different. The model filled `ages` with "All ages are welcome to join this monthly gathering...," a sentence that isn't on the poster. It couldn't leave a blank empty even where blanks were allowed, so it filled the blank with something plausible. Images call for the same caution as text.

Being able to work with images opens up more things you can do. You could read the title off a book cover, or turn a handwritten sign-up form into data. Keep in mind, though, that images use far more tokens than text. This one small poster took about 250 tokens, and a large photo can hit the 4096-token limit from [Chapter 12](ch12-openai-compatible-api-basics.md) in no time. In this book, we'll stop at this taste.

## 14.5 AI Practice: A Review Analyzer and an Event Extractor {#s14-5}

### A Review Analyzer

`data/reviews.txt` holds six comments from library users. Analyze all of them and count the results. If you see a `ValidationError`, see [Appendix B](appendix-b-error-dictionary.md), [Section B.4](appendix-b-error-dictionary.md#sB-4).

```{.python filename="s05_reviews.py"}
"""Analyze every review in a file and count the results."""

from models import Review
from s03_pydantic import analyze_review


def makes_sense(review: Review) -> bool:
    if review.sentiment == "positive":
        return review.score >= 3
    if review.sentiment == "negative":
        return review.score <= 3
    return True


counts = {"positive": 0, "negative": 0, "neutral": 0}

with open("data/reviews.txt", encoding="utf-8") as file:
    reviews = file.read().splitlines()

for text in reviews:
    if not text.strip():
        continue
    review = analyze_review(text)
    if review is None:
        continue
    counts[review.sentiment] += 1
    print(f"{review.score}/5 {review.sentiment:8} {text}")
    if not makes_sense(review):
        print("   ^ Sentiment and score don't agree. Check by hand.")

print(counts)
```

```
python s05_reviews.py
```

```
5/5 positive Story Time was the highlight of our week!
1/5 negative The study room was booked even though I reserved it.
5/5 positive The Wi-Fi works.
5/5 positive The staff helped me find three books on bees in five minutes.
1/5 negative I waited twenty minutes at the help desk and nobody came.
2/5 negative The new e-book app keeps logging me out.
{'positive': 3, 'negative': 3, 'neutral': 0}
```

We imported `analyze_review()` from [Section 14.3](ch14-structured-output.md#s14-3) and used it here. The demo code in `s03_pydantic.py` sits inside `if __name__ == "__main__":`, which you learned about in [Chapter 8](ch08-errors-and-modules.md), so it doesn't run when the file is imported. Comments where `analyze_review()` returned `None` are checked with `is None` from [Section 6.5](ch06-functions.md#s6-5) and skipped with `continue` from [Section 4.4](ch04-lists-and-loops.md#s4-4).

Using `review.sentiment` as the key, we counted the results in a dictionary, as in [Chapter 5](ch05-dictionaries-and-data-structures.md). The `{review.sentiment:8}` in the f-string means "print it so it takes up 8 spaces." It's there to line up the columns.

### When the Shape Is Right but the Content Isn't

Pydantic checks shapes. It checks that `sentiment` is one of the three values and that `score` is between 1 and 5. But "positive, with a score of 1" has nothing wrong with its shape. Content that contradicts itself like this is something you have to check for separately.

That's what `makes_sense()` does. If an answer is positive with a score below 3, or negative with a score above 3, it flags the answer for a person to check. It leaves `"neutral"` unflagged to keep the example short, though you could also check `2 <= review.score <= 4`.

In this run, with `temperature=0`, nothing got flagged. But as we mentioned earlier, running with the default `temperature` gave "positive, with a score of 1," and this check catches answers like that. Leave the shape check to Pydantic, and the meaning check to your own code.

"The Wi-Fi works." comes out positive, with a score of 5, again. The same thing happened in [Chapter 13](ch13-prompts-and-conversations.md), even with few-shot examples. It's a judgment call that neither the shape check nor the meaning check catches. For borderline cases like this, in the end, a person has to set the standard and check.

### Pulling Event Information Out of a Notice

Structured output isn't only for sorting. It's also for pulling out information that's scattered through a piece of writing. Here's the event notice, `data/events_notice.txt`:

```
Events at Willow Creek Library

Story Time is for children ages 2 to 5. It runs every Wednesday at 10:30.

Grown-ups who love talking about books can join the Book Club on the first Thursday of each month at 18:30.

Teens can learn to code at Teen Code Club, every Saturday at 14:00.
```

Pull out the name, day, time, and audience of each event from this text.

```{.python filename="s05_extract_events.py"}
"""Pull structured event data out of a plain-text notice."""

from pydantic import ValidationError

from models import EventList
from settings import AI_MODEL, client

with open("data/events_notice.txt", encoding="utf-8") as file:
    notice = file.read()

try:
    response = client.responses.parse(
        model=AI_MODEL,
        instructions="List every event in the notice. Use only facts in it.",
        input=notice,
        text_format=EventList,
        temperature=0,
        reasoning={"effort": "none"},
    )
    event_list = EventList.model_validate_json(response.output_text)
except ValidationError:
    event_list = None

if event_list is None:
    print("Couldn't read any events from the notice.")
else:
    for event in event_list.events:
        print(f"{event.name}: {event.day} at {event.time} "
              f"(ages: {event.ages})")
```

```
python s05_extract_events.py
```

```
Story Time: Wednesday at 10:30 (ages: 2 to 5)
Book Club: First Thursday of each month at 18:30 (ages: Grown-ups who love talking about books)
Teen Code Club: Saturday at 14:00 (ages: Teens)
```

The call sits inside `try`, and the loop only runs if `event_list` isn't `None`, the same safety net you used for reviews in [Section 14.3](ch14-structured-output.md#s14-3). If the model's answer doesn't fit `EventList`, you get a message instead of a crash.

A single `EventList` model brought back several events as a list. Each sentence in the notice is shaped differently, yet out came three pieces of data with the same shape. The event dictionaries you made by hand in [Chapter 5](ch05-dictionaries-and-data-structures.md) are now made for you by the AI, from plain text. You can save data like this as JSON or CSV, too, as in [Chapter 7](ch07-strings-and-files.md).

`ages` came back with the notice's own wording, like "Grown-ups who love talking about books." If you want a stricter format, use `Literal` to set the values it can choose from.

Now you can make the AI return clean, verified data. Next, in [Chapter 15](ch15-embeddings-and-rag.md), you'll give the AI access to your own documents so it stops guessing Willow Creek Library's rules.

## Summary

- Free-form answers are good for people but hard for programs to use. Getting answers back in a set shape is called structured output.
- You can set the shape of an answer with a JSON schema and pass it in with `text={"format": ...}`.
- Pydantic defines shapes with type hints. Pass a model to `responses.parse(text_format=model)`, and you get an object back in `output_parsed`. Narrow down the allowed values with `Literal` and `Field(ge=, le=)`.
- Check the AI's answer once more with `model_validate_json()`, and handle `ValidationError`. Do sorting and extraction with `temperature=0`.
- Send an image along with `input_image`, and you can pull structured data out of images too. Check that the model doesn't make up information that isn't there.
- Pydantic checks the shape, and your code checks the meaning. Even when the shape is right, the content can contradict itself.

## Exercises

1. **Three book picks.** ★★☆ Ask for three classic novels to recommend to teenagers, and get them back as a list of `BookPick` models, each with a title, an author, and a one-sentence reason. Wrap the list in an outer model like `EventList`, since `text_format` needs a `BaseModel` subclass. You can require exactly three items with `Field(min_length=3, max_length=3)` (checked by `model_validate_json()` even if a model or server ignores length rules in the schema). Print the numbered results and check whether each reason really is one sentence—you'll find that a `description` can't force the model to follow it.

2. **From a free-form message to a form.** ★★☆ People who want to sign up as members have sent free-form messages. Pull out each person's name, email, and whether they want the newsletter. Some messages have no email, so use `str | None`, and tell the AI in the system prompt to leave missing information as `null` (JSON's version of `None`).

3. **Ask again when it breaks the rules.** ★★★ Make a `Rating` model with a star rating (1 to 5) and a mood (`happy`, `unhappy`, or `mixed`), and write a function that rates a visitor's review. Check the result with `model_validate_json()`, and if you get a `ValidationError`, ask again, up to three times. (Keep the `responses.parse()` call inside the `try` block too, as in `analyze_review()`.) Compare it with the retry function from [Chapter 8](ch08-errors-and-modules.md).
