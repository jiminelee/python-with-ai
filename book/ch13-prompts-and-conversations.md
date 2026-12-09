# Chapter 13: Prompts and Conversations

The `Chatbot` you built in [Chapter 9](ch09-classes.md) has a personality and a memory. But use it for a while, and three things start to bother you.

First, sloppy questions get sloppy answers. Second, if the conversation runs long enough, it eventually runs into the 4096-token limit from [Chapter 12](ch12-openai-compatible-api-basics.md). Third, nothing shows up on the screen until the whole answer is ready, so it looks frozen for ten seconds or more.

You can fix all three. You'll learn to write prompts that get the answers you're after, and to keep the chatbot's memory under the limit. Then you'll add streaming, which shows the answer as it's being written. The `Chatbot` class you finish at the end of this chapter moves onto a server, as is, in [Chapter 16](ch16-turning-your-ai-into-an-api.md).

Here's what you'll learn:

- What goes into a good prompt: role, context, format, and examples
- How to give a chatbot a personality with a system prompt
- How to limit the length of a conversation's memory
- How to get good results from a small model
- How streaming works, and what generators and `yield` are
- How to finish the terminal chatbot

> **How to read this chapter.** [Section 13.5](ch13-prompts-and-conversations.md#s13-5) has the most unfamiliar Python in the book: generators and `yield`. If they don't click the first time, that's normal. The code in [Section 13.6](ch13-prompts-and-conversations.md#s13-6) runs either way, and generators come back in [Chapter 16](ch16-turning-your-ai-into-an-api.md), so you can keep going and return to them later.

The examples for this chapter are in `companion/ch13/`. Set up the folder (`.venv`, `requirements.txt`, and `.env`) as [Appendix F](appendix-f-chapter-setup.md) describes.

## 13.1 What Makes a Good Prompt {#s13-1}

What happens if you ask the AI for something without much thought?

```{.python filename="s01_prompt_parts.py"}
"""A vague prompt, then the same request with role, context, and format."""

from settings import AI_MODEL, client


def ask(prompt: str, system: str | None = None) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        instructions=system,
        reasoning={"effort": "none"},
    )
    return response.output_text


print(ask("Write about our story time."))
```

```
Since I don't have access to your personal memories or the specific context of *our* past interactions in this new session, I can't recall the exact plot twists, characters, or feelings from a previous conversation unless they were part of this current chat.

However, here is a reflection on what "story time" often evokes, and how we can build one together right now:

***

### The Spark of Narrative
Storytime is more than just recounting facts; it's the ritual of **connection**. ...
```

(The real answer is about three times this long. It's a deliberately vague request, so it can take more than a minute on your computer. If you'd rather not wait, put a `#` at the start of that `print(ask(...))` line. It turns into a comment, and Python skips it.)

We wanted a notice about the library's Story Time event. Instead, the AI took "our story time" to mean an earlier conversation, and spent 86 seconds writing an essay about the meaning of stories. The AI didn't do anything wrong. We never said what we wanted.

Let's ask for the same thing again.

```{.python filename="s01_prompt_parts.py"}
system = "You write short, warm notices for Willow Creek Library."
prompt = """Write a notice about Story Time.

Facts:
- For children ages 2 to 5
- Every Wednesday at 10:30
- No sign-up needed

Format: plain text, two sentences, no emoji."""

print("---")
print(ask(prompt, system))
```

```
python s01_prompt_parts.py
```

Running `s01_prompt_parts.py` runs both parts in order, so the vague answer and `---` print above this result:

```
Join us every Wednesday at 10:30 for Story Time, a wonderful opportunity for children aged two to five. You do not need to sign up in advance; simply come ready to explore books and fun with us.
```

This time it's exactly the notice we wanted. The prompt had four ingredients:

1. **Role**: who's doing the writing. Here, it's "someone who writes notices for Willow Creek Library." It went in the system prompt.
2. **Context**: the facts the model needs. Here, that's the age group, the day and time, and whether you need to sign up. The model doesn't know our library, so you have to hand it every fact it needs.
3. **Format**: the shape of the answer. Here, plain text, two sentences, no emoji.
4. **Examples**: a sample of the answer you want. We didn't use one this time. You'll see one in [Section 13.4](ch13-prompts-and-conversations.md#s13-4).

A string wrapped in three double quotes (`"""`) can run across several lines. It's the same syntax as the docstrings in [Chapter 8](ch08-errors-and-modules.md). The line breaks go into the string as is, so you can lay out a long prompt over several readable lines.

A good prompt is like a request to a coworker on their first day. They're smart, but they don't know a thing about our library, and they can't ask you follow-up questions. Tell them what you want, why, and in what shape, all in one go.

## 13.2 Giving a Chatbot a Personality {#s13-2}

Since [Chapter 6](ch06-functions.md), you've been passing a system prompt with `instructions`. A system prompt doesn't ask a question. It decides who's answering. Let's ask the same question with three different personalities.

```{.python filename="s02_personality.py"}
"""Same question, three personalities."""

from settings import AI_MODEL, client

QUESTION = "Can I renew a book that someone else has placed a hold on?"
FACTS = "Library rule: items with a hold on them can't be renewed."

personalities = {
    "help desk": "You are a calm, clear library help desk. One sentence.",
    "pirate": "You are a pirate who works at the library. One sentence.",
    "poet": "You answer every question as a short rhyming couplet.",
}

for name, personality in personalities.items():
    response = client.responses.create(
        model=AI_MODEL,
        instructions=personality + " " + FACTS,
        input=QUESTION,
        reasoning={"effort": "none"},
    )
    print(f"[{name}] {response.output_text}\n")
```

```
python s02_personality.py
```

```
[help desk] No, you cannot renew a book if it already has a hold request from another patron.

[pirate] Ahoy there, matey! I'm afraid those books are locked away like buried treasure until the previous holder's claim drops to zero, so no renewing for you till then.

[poet] The library says you cannot, so you must wait for the turn.
Renewal is not allowed when one has placed their hold upon.
```

The three sound completely different, but they all say the same thing: you can't renew a book that has a hold on it. That's because the system prompt held the library's rule (the facts) along with the personality (the tone). As with the event information in [Chapter 5](ch05-dictionaries-and-data-structures.md), the three personalities are stored in a dictionary, and the code loops over them.

When you set a personality, write down what the chatbot should and shouldn't do, not only how it should sound. Things like "answer in one sentence," "if you don't know, say so," and "suggest asking a staff member." The system prompts behind real services can run several pages. As you'll see in [Section 13.6](ch13-prompts-and-conversations.md#s13-6), though, small models don't always follow instructions like these.

## 13.3 Conversation Memory and Its Limits {#s13-3}

In [Chapter 5](ch05-dictionaries-and-data-structures.md), you sent the whole message list every time so the AI would remember the conversation. In [Chapter 12](ch12-openai-compatible-api-basics.md), you saw that once the list gets long enough, it goes over the 4096-token limit, and going over gives you a `BadRequestError`. So what do you do?

The most straightforward fix is to keep only the most recent messages. People do the same thing in a long conversation. They forget what was said long ago and remember what was said lately.

```{.python filename="s03_memory_limit.py"}
"""Keep only the most recent messages so the conversation fits."""


def trim_history(messages: list[dict], max_messages: int = 6) -> list[dict]:
    if len(messages) <= max_messages:
        return messages
    return messages[-max_messages:]
```

Think back to slicing with negative indexes in [Chapter 4](ch04-lists-and-loops.md). `messages[-6:]` means "from the sixth from the end, through to the end." In other words, the last 6. Keep `max_messages` at least 2 (and even) so you always keep complete user-and-assistant pairs.

```{.python filename="s03_memory_limit.py"}
if __name__ == "__main__":
    history = []
    for number in range(1, 6):
        history.append({"role": "user", "content": f"question {number}"})
        history.append({"role": "assistant", "content": f"answer {number}"})

    print(len(history), "messages in the full history")
    for message in trim_history(history):
        print(message["role"], "-", message["content"])
```

```
python s03_memory_limit.py
```

```
10 messages in the full history
user - question 3
assistant - answer 3
user - question 4
assistant - answer 4
user - question 5
assistant - answer 5
```

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 20, "rankSpacing": 25}}}%%
flowchart TD
    subgraph all["full history (10 messages)"]
        direction LR
        p1["Q1, A1"] --- p2["Q2, A2"] --- p3["Q3, A3"] --- p4["Q4, A4"] --- p5["Q5, A5"]
    end
    all -- "messages[-6:]" --> kept["sent to the AI:<br/>Q3 A3 Q4 A4 Q5 A5"]
```
*Figure 13-1: Trimming the conversation history. Only the last `max_messages` messages go to the AI.*

Of the ten messages, only the last six are left, which covers the three most recent exchanges. How many to keep depends on how long each message tends to be. With short questions and answers, even twenty or so fit comfortably within 4096 tokens.

This approach works, but it has a downside.

The chatbot forgets names or conditions the user mentioned early in the conversation. So real services sometimes have the AI summarize the older part of the conversation into something shorter, or put important information in the system prompt separately. This book sticks with keeping only the recent messages.

Also keep in mind that counting messages doesn't tell you the exact number of tokens. If people paste long documents into the conversation, you should trim by tokens instead of by message count. You can check the token count with `usage` from [Chapter 12](ch12-openai-compatible-api-basics.md).

## 13.4 Getting the Most from a Small Model {#s13-4}

The model in this book is a small one that runs on a laptop. It makes mistakes more often than the big models in the cloud. We saw plenty of them while writing this book.

In [Chapter 2](ch02-values-and-variables.md), it made Darcy into Elizabeth's cousin. In [Chapter 3](ch03-making-decisions.md), it added "another two weeks" for renewals, which isn't in the notice. In [Chapter 7](ch07-strings-and-files.md), it made up a novel that doesn't exist, then kept correcting itself for minutes without stopping.

Here are some tips for getting good answers out of a small model:

1. **Give it one job at a time.** Instead of "translate this, summarize it, and give it a title," ask three separate times. You'll get more accurate results. You'll try this in Exercise 1.
2. **Set the length and shape of the answer.** Write things like "in one sentence" or "only the title and author." Open-ended questions invite long, off-track answers ([Section 13.1](ch13-prompts-and-conversations.md#s13-1), [Chapter 7](ch07-strings-and-files.md)).
3. **Put the facts it needs in the prompt.** Whatever the model doesn't know, it makes up. The summary in [Chapter 7](ch07-strings-and-files.md) talked about our rules, not some other library's, because we sent the guide along. [Chapter 15](ch15-embeddings-and-rag.md) builds on this idea.
4. **Lower the `temperature` for work that has to be exact** ([Section 12.6](ch12-openai-compatible-api-basics.md#s12-6)).
5. **Show it examples.** You'll do that right below.
6. **Check the result with code.** You'll learn how in [Chapter 14](ch14-structured-output.md).

### Showing Examples: Few-Shot

Let's sort library users' comments into positive, negative, and neutral. First, let's see what happens when we ask casually, without any examples (or even mentioning "neutral").

```{.python filename="s04_small_models.py"}
"""Small models do better with examples and one job at a time."""

from settings import AI_MODEL, client

COMMENTS = [
    "Story Time was the highlight of our week!",
    "The study room was booked even though I reserved it.",
    "The Wi-Fi works.",
]


def ask(prompt: str) -> str:
    response = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        temperature=0,
        reasoning={"effort": "none"},
    )
    return response.output_text.strip()


for comment in COMMENTS:
    print(repr(ask("Is this comment positive or negative? " + comment)))
```

```
'This comment is **positive**.\n\nThe phrase "highlight of our week" indicates that the experience was excellent, memorable, and the best part of the speaker\'s time. The exclamation mark further emphasizes their enthusiasm and satisfaction.'
'This comment is **negative**.\n\nThe phrase "even though I reserved it" implies ...'
'This comment is **positive**.\n\nThe phrase "The Wi-Fi works" indicates that the service is functioning correctly without issues, ...'
```

(The second and third answers are shortened.)

The judgments are mostly right, but every answer comes with a long explanation and `**` symbols. That's a problem if a program needs to take this answer and do one thing for positive and another for negative. We printed with `repr()` so you can see that the answers even contain line breaks (`\n`).

This time, let's put three examples in the prompt. Showing a few examples like this is called **few-shot prompting**. Asking without examples is called zero-shot.

```{.python filename="s04_small_models.py"}
FEW_SHOT = """Label each library comment as positive, negative, or neutral.
Answer with one word.

Comment: The new mystery shelf is wonderful.
Label: positive

Comment: Nobody answered the phone at the help desk.
Label: negative

Comment: The library opens at nine.
Label: neutral

"""

print("---")
for comment in COMMENTS:
    prompt = FEW_SHOT + f"Comment: {comment}\nLabel:"
    print(repr(ask(prompt)))
```

```
python s04_small_models.py
```

Running `s04_small_models.py` runs both parts in order, so the zero-shot answers and `---` print above these results:

```
'positive'
'negative'
'positive'
```

Now it answers with one word only. The explicit "Answer with one word" instruction and the examples worked together to lock in the shape: "Comment:" followed by "Label:" and a single word. Ending the prompt with `Label:` got the model to write its answer right in that spot.

But look at the third one. "The Wi-Fi works." is neither praise nor complaint. It's a plain fact, so neutral seems right.

We even included a neutral example ("The library opens at nine."), and the model still said positive. Examples lock in the shape of the answer, but they don't fix the judgment behind it. If the labels really matter, add more examples, have a person check them, or use a bigger model.

> **Don't hide a small model's limits. Plan for them.** The examples in this book work reliably with a small model because they use tips like these. Even so, the model gets things wrong. That's why, from the next chapter on, you'll check the model's answers with code ([Chapter 14](ch14-structured-output.md)) and hand it whatever it doesn't know, found in your documents ([Chapter 15](ch15-embeddings-and-rag.md)).

## 13.5 Streaming Answers and Generators {#s13-5}

Until now, you've gotten the AI's answer all at once, after it finished writing. The 4b model takes over ten seconds to write three sentences, and the screen looks frozen the whole time. But in the terminal chat in [Chapter 1](ch01-running-ai-on-your-computer.md) (`ollama run`), the answer showed up a word at a time. Your code can do that too. This is called **streaming**.

```mermaid
---
displayMode: compact
---
gantt
    dateFormat  s
    axisFormat  %S s
    todayMarker off
    section No streaming
    Waiting (nothing on screen) :a1, 0, 12s
    Whole answer                :milestone, 12, 0s
    section Streaming
    Words keep arriving         :b1, 1, 11s
    First words                 :milestone, 1, 0s
    more                        :milestone, 3, 0s
    more                        :milestone, 5, 0s
    more                        :milestone, 7, 0s
    more                        :milestone, 9, 0s
    Last words                  :milestone, 12, 0s
```
*Figure 13-2: Without streaming, you wait until the whole answer is done. With streaming, the first piece arrives almost right away, and after that, each new piece arrives as soon as it's written.*

### Getting a Stream with for

Put `stream=True` into `create()`, and instead of handing you the whole answer at once, it hands you a **stream** that passes along each piece as soon as it's ready.

```{.python filename="s05_streaming.py"}
"""Get the answer piece by piece as the model writes it."""

from collections.abc import Iterator

from settings import AI_MODEL, client

stream = client.responses.create(
    model=AI_MODEL,
    input="Describe a quiet reading room in three sentences.",
    reasoning={"effort": "none"},
    stream=True,
)

for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
print()
```

Running `s05_streaming.py` runs all four examples in this section in order; here is the first output, where the answer flows out a few letters at a time:

```
A floor-to-ceiling window frames the rolling cityscape, while thick wool carpets and plush armchairs absorb every footstep and whisper. The air smells faintly of vanilla from the corner bookshelf and carries the soft hum of distant traffic muffled by heavy drapes. Only the scratching of a pen on paper and the rustling of turning pages break the profound stillness that fills the space.
```

- You can take things out of a stream one at a time with `for`, like a list in [Chapter 4](ch04-lists-and-loops.md). Each thing you take out is called an **event**.
- Events come in different kinds (`type`), such as "started writing the answer," "a piece of text arrived," and "finished the answer." The one we need is `"response.output_text.delta"`, which means a piece of text has arrived. The piece itself is in `event.delta`. The kinds of events and their names are listed in the streaming guide in OpenAI's documentation.
- `end=""` in `print()` keeps it from starting a new line, as you saw in [Chapter 6](ch06-functions.md). `flush=True` means "don't hold on to it, send it to the screen right now." Without it, Python may collect a bit of text and print it in batches, and you'd lose the flowing effect.
- The `from collections.abc import Iterator` at the top isn't used in this code yet. You'll use it in a moment, when we write a function.

### return Hands Over Once, yield Hands Over as It Goes

We'd like to wrap this streaming code in a function, like `ask_ai()` in [Chapter 6](ch06-functions.md). What if we hand back the pieces with `return`, the way `ask_ai()` does?

```{.python filename="s05_streaming.py"}
def first_try(prompt: str) -> str:
    stream = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        reasoning={"effort": "none"},
        stream=True,
    )
    for event in stream:
        if event.type == "response.output_text.delta":
            return event.delta  # leaves the function on the first piece
    return ""


print(repr(first_try("Describe a quiet reading room in three sentences.")))
```

```
'Soft'
```

Only the first piece of the answer came out. That's because `return` ends the function the moment it hands back a value. The function ended as soon as it handed over the first piece, and the `for` loop stopped right there with it. (The `return ""` at the end is for when no pieces arrive at all.)

You could collect all the pieces and `return` once at the end. But then you'd wait for the whole answer to be written, which defeats the point of streaming. What you need is a function that hands over each piece as soon as it's ready, without ending, and then waits for the next one. That's what `yield` does. Let's look at a small example first.

```{.python filename="s05_streaming.py"}
def hand_out(titles: list[str]) -> Iterator[str]:
    for title in titles:
        print(f"  (finding {title})")
        yield title


for book in hand_out(["Dune", "Matilda", "Holes"]):
    print("Got", book)
```

```
  (finding Dune)
Got Dune
  (finding Matilda)
Got Matilda
  (finding Holes)
Got Holes
```

This function has `yield` where you'd expect `return`. Look at the output. "finding" and "Got" take turns. That means the function didn't find all three books first and hand them over together.

Let's walk through what happened:

1. The `for` loop asks for the first value. The function runs, finds Dune, hands it over at `yield`, and pauses right there.
2. The body of the `for` loop gets Dune and prints "Got Dune."
3. The `for` loop asks for the next value. The function picks up where it paused, finds Matilda, and hands it over.
4. When the books run out and the function ends, the `for` loop ends too.

Think of two librarians. The one who uses `return` finds all three books and then hands them to you in one stack. The one who uses `yield` hands you each book as soon as they find it, then waits until you ask for the next one. Streaming needs the second kind, because we want each piece of text the moment the AI writes it.

When you call a function that has `yield` in it, you get back something called a **generator**. For now, it's enough to think of it as "something you take values out of, one at a time, with `for`." Two catches trip up beginners. First, calling a generator function doesn't run the code inside it yet—the body only starts running when a `for` loop asks for the first value. Second, a generator is single-use: once you've looped through its values, it's empty, so call the function again if you need a fresh pass.

There's a new name in the return type hint on the function's first line: `Iterator`. In [Chapter 6](ch06-functions.md), you wrote what a function returns with hints like `-> int` and `-> str`. But a generator function doesn't return one value. It keeps producing values, one at a time. In Python, something that produces values one at a time like this is called an **iterator**, and in a type hint, you write it as `Iterator`.

Inside the square brackets, you write what it produces. It works the same way `list[str]` meant "a list of strings" in [Chapter 6](ch06-functions.md). So `-> Iterator[str]` means "produces strings, one at a time." `hand_out()` produces book titles one at a time, so it's `Iterator[str]`.

Unlike `int` or `list`, `Iterator` isn't a name Python knows from the start. So you bring it in at the top of the file with `from collections.abc import Iterator`. It's the line that sat at the top of the streaming code earlier. `collections.abc` is part of Python's standard library, so there's nothing to install.

### Writing stream_answer()

Now let's wrap streaming in a generator function.

```{.python filename="s05_streaming.py"}
def stream_answer(prompt: str, system: str | None = None) -> Iterator[str]:
    stream = client.responses.create(
        model=AI_MODEL,
        input=prompt,
        instructions=system,
        reasoning={"effort": "none"},
        stream=True,
    )
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta
```

It looks almost the same as `ask_ai()` from [Chapter 6](ch06-functions.md). The differences are that it passes `stream=True`, and that instead of returning the answer, it yields the pieces. Code that uses this function doesn't need to know details like the kinds of stream events.

```{.python filename="s05_streaming.py"}
if __name__ == "__main__":
    print("---")
    for piece in stream_answer(
        "Name three things to do at a library. One short line each."
    ):
        print(piece, end="", flush=True)
    print()
```

Running `s05_streaming.py` runs all the examples in this section in order. The part below is the output from `stream_answer()` at the end.

```
python s05_streaming.py
```

```
---
Browse the vast collection of books for your next read or research project.
Consult the reference materials and online databases for reliable information.
Join a study group or attend workshops to learn new skills in quiet spaces.
```

You'll keep using this streaming pattern throughout the book. In [Chapter 16](ch16-turning-your-ai-into-an-api.md), you'll pass `Chatbot.stream()` to a FastAPI server. In [Chapter 17](ch17-final-project.md), a version of `stream_answer()` powers the Library Q&A server so answers flow straight to a web page.

## 13.6 AI Practice: The Finished Terminal Chatbot {#s13-6}

Now let's put everything from this chapter into the `Chatbot` from [Chapter 9](ch09-classes.md). This class is the finished version of the book's chatbot, and [Chapter 16](ch16-turning-your-ai-into-an-api.md) copies this file to use it. We'll build it in two passes: first a version that works when everything goes well, then the version that also copes when it doesn't. If an error stops it, [Appendix B](appendix-b-error-dictionary.md), [Section B.3](appendix-b-error-dictionary.md#sB-3) lists the AI errors you're most likely to see.

Here's the first pass:

```{.python filename="s06_chatbot_basic.py"}
"""A first version of the Chatbot: a memory limit and streaming."""

from collections.abc import Iterator

from openai import OpenAI


class Chatbot:
    def __init__(
        self,
        client: OpenAI,
        model: str,
        personality: str,
        max_messages: int = 20,
    ):
        self.client = client
        self.model = model
        self.personality = personality
        self.max_messages = max_messages
        self.messages = []

    def _remember(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        self.messages = self.messages[-self.max_messages:]

    def ask(self, question: str) -> str:
        self._remember("user", question)
        response = self.client.responses.create(
            model=self.model,
            input=self.messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
        )
        self._remember("assistant", response.output_text)
        return response.output_text

    def stream(self, question: str) -> Iterator[str]:
        self._remember("user", question)
        answer = ""
        stream = self.client.responses.create(
            model=self.model,
            input=self.messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
            stream=True,
        )
        for event in stream:
            if event.type == "response.output_text.delta":
                answer += event.delta
                yield event.delta
        self._remember("assistant", answer)

    def reset(self) -> None:
        self.messages = []
```

Here's what changed from the `Chatbot` in Chapters 9 and 10:

- *A memory limit*: It takes `max_messages`, and every time it adds a message, it keeps only the last few, as in [Section 13.3](ch13-prompts-and-conversations.md#s13-3).
- *The `_remember()` method*: Adding a message and trimming the list now happen in one place. The underscore at the start of the name is a convention that means "a method used only inside the class." You can call it from outside, but you're not supposed to.
- *The `stream()` method*: This is `stream_answer()` from [Section 13.5](ch13-prompts-and-conversations.md#s13-5), moved into the class as a method. While it yields each piece, it also collects the pieces in `answer`. When the stream ends, it adds the finished answer to memory. That way, the AI knows what it said when the next question comes.

The companion file `s06_chatbot_basic.py` also includes a short `if __name__ == "__main__":` block at the bottom so you can run it directly.

This version works as long as nothing goes wrong. But something will. Ollama might not be running, or a connection might drop partway through an answer. Then the question has already been added to memory, but no answer follows it. The next call would send a conversation with a question nobody answered.

The finished version cleans up after itself. This is the file [Chapter 16](ch16-turning-your-ai-into-an-api.md) uses, so it's worth a slow read:

```{.python filename="chatbot.py"}
"""The Chatbot from Chapter 9, now with a memory limit and streaming."""

from collections.abc import Iterator

from openai import OpenAI


class Chatbot:
    def __init__(
        self,
        client: OpenAI,
        model: str,
        personality: str,
        max_messages: int = 20,
    ):
        self.client = client
        self.model = model
        self.personality = personality
        self.max_messages = max_messages
        self.messages = []

    def _remember(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})
        self.messages = self.messages[-self.max_messages:]

    def ask(self, question: str) -> str:
        # Build a temporary list so a failed call leaves self.messages alone.
        messages = self.messages + [{"role": "user", "content": question}]
        response = self.client.responses.create(
            model=self.model,
            input=messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
        )
        self._remember("user", question)
        self._remember("assistant", response.output_text)
        return response.output_text

    def stream(self, question: str) -> Iterator[str]:
        messages = self.messages + [{"role": "user", "content": question}]
        answer = ""
        stream = self.client.responses.create(
            model=self.model,
            input=messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
            stream=True,
        )
        for event in stream:
            if event.type == "response.output_text.delta":
                answer += event.delta
                yield event.delta
        # Save both turns only after the full answer finishes.
        self._remember("user", question)
        self._remember("assistant", answer)

    def reset(self) -> None:
        self.messages = []
```

What's new in the finished version is how it protects `self.messages` when something goes wrong:

- *Don't save until the answer arrives.* Instead of adding the question to `self.messages` up front, both `ask()` and `stream()` build a temporary list `messages = self.messages + [{"role": "user", "content": question}]` and send that. Keep `max_messages` at least 2 (and even) so you always keep complete user-and-assistant pairs (it caps how many *past* messages stay in memory). Each request sends up to `max_messages` past messages plus the new question.
- *Clean failure automatically.* If the API call fails in `ask()`, or if a stream stops partway in `stream()`, the code never reaches `self._remember(...)`. So `self.messages` stays completely untouched—no half-finished turn, and no older messages dropped by mistake. Once the full answer arrives, both the question and the answer are saved together as a pair.

Here's the terminal program that uses this class:

```{.python filename="s06_terminal_chat.py"}
"""The finished terminal chatbot for Willow Creek Library."""

from chatbot import Chatbot
from settings import AI_MODEL, client

PERSONALITY = (
    "You are the friendly help desk at Willow Creek Library. "
    "Use plain text. Answer in one to three short sentences. "
    "If you don't know a library rule, say so and suggest asking the staff."
)


def main() -> None:
    bot = Chatbot(client, AI_MODEL, PERSONALITY, max_messages=10)
    print("Willow Creek Library help desk. Type 'reset' or 'quit'.")

    while True:
        question = input("\nYou: ").strip()
        if question.lower() == "quit":
            break
        elif question.lower() == "reset":
            bot.reset()
            print("(Starting a new conversation.)")
        elif question:
            print("Helper: ", end="", flush=True)
            for piece in bot.stream(question):
                print(piece, end="", flush=True)
            print()

    print("Bye!")


if __name__ == "__main__":
    main()
```

```
python s06_terminal_chat.py
```

```
Willow Creek Library help desk. Type 'reset' or 'quit'.

You: How long can I borrow a book?
Helper: Most borrowed books stay with us for two weeks unless they are part of our special collection items. Please check our website or ask any staff member at the desk for specific exceptions.

You: And if I need it longer?
Helper: You can usually renew your loan once online as long no one else has requested it. If a hold is already placed, you may need to request an extension by talking to our staff directly.

You: reset
(Starting a new conversation.)

You: What did I just ask?
Helper: That's an interesting question to ask the help desk! We'd be happy to tell you exactly what you've asked if you'd like. Did I miss something in my instructions?

You: quit
Bye!
```

Mechanically, it works perfectly. The answers flow out, the second question, "And if I need it longer?", remembers the earlier conversation, and `reset` wipes the memory. In a real app, wrap `bot.stream(question)` in `try`/`except` (as in [Section 12.7](ch12-openai-compatible-api-basics.md#s12-7)) so the loop stays alive if Ollama stops.

But look at what the answers say. At Willow Creek Library, the loan period is 21 days, and you can renew twice online. The chatbot said "two weeks" and "once." The system prompt told it to say so if it doesn't know a rule, and yet the model confidently recited the usual rules of some other library.

None of the tips in this chapter can fix this, because the model doesn't know our library's rules. You could put the facts in the prompt, as with the Story Time notice in [Section 13.1](ch13-prompts-and-conversations.md#s13-1). But putting the whole guide in every time would blow past the context limit from [Chapter 12](ch12-openai-compatible-api-basics.md). You'll solve that in [Chapter 15](ch15-embeddings-and-rag.md) by searching the guide and sending only the relevant pieces. First, though, [Chapter 14](ch14-structured-output.md) shows you how to get the AI's answers back as clean, predictable data your code can check and use directly.

## Summary

- A good prompt has a role, context (facts), a format, and examples. Write it as if you're asking a smart coworker who knows nothing about your work, all in one go.
- A system prompt sets the chatbot's personality and the rules it should follow.
- Keep only the recent messages in the conversation history so it stays within the context limit. You can trim it with `messages[-n:]`.
- Give a small model one job at a time, a set length and format, the facts it needs, a low `temperature`, and examples (few-shot). Examples lock in the shape of the answer, but they don't fix the judgment behind it.
- `stream=True` gets the answer piece by piece. A function with `yield` returns a generator, which produces values one at a time as they're ready. `return` hands over once. `yield` hands over as it goes.
- The finished `Chatbot` has a memory limit and streaming. But it still doesn't know our library's rules.

## Exercises

1. **One job at a time.** ★☆☆ You want to translate the Spanish notice "La biblioteca está cerrada el 1 de enero. Los demás días, el horario normal se mantiene." into English and then summarize it in eight words or fewer. Don't ask for both at once. Do it in two steps: get only the translation, then send that translation back and get the summary. In each step's prompt, set the shape of the answer.

2. **A word generator.** ★★☆ Write a generator function that yields the words in a text file one at a time. Use it to print the first five words, and to count all the words. (Remember from [Section 13.5](ch13-prompts-and-conversations.md#s13-5) that a generator is single-use, so call your function fresh for each task.) Also check that it works if you read the file one line at a time instead of all at once (a file object can hand you its lines one at a time with `for`, too). You can test it on `README.md` or `../ch07/data/borrowing.txt`.

3. **A chatbot with commands.** ★★★ Build a terminal chatbot with the `Chatbot` from [Section 13.6](ch13-prompts-and-conversations.md#s13-6). Typing `/history` should show the messages in its memory, one per line (with the content cut at 60 characters), and typing `/quit` should end the program. After each answer finishes streaming, print how many words it was. Set `max_messages` to a small number, chat for a while, and use `/history` to check that old messages really do disappear.
