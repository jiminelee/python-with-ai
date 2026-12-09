# Chapter 12: OpenAI-Compatible API Basics

So far, the code that calls the AI has looked almost the same every time. You put a model and a question into `client.responses.create()` and pulled out `output_text`. In [Chapter 11](ch11-the-internet-and-apis.md), you looked underneath, all the way down to HTTP.

In Part 3, you'll really put the AI to work. You'll shape conversations with prompts, memory limits, and streaming ([Chapter 13](ch13-prompts-and-conversations.md)). Then you'll get structured answers ([Chapter 14](ch14-structured-output.md)) and have the AI answer from your own documents ([Chapter 15](ch15-embeddings-and-rag.md)).

Before that, this chapter gives you a solid foundation. You'll see what the client does and what's in a response. You'll learn how to choose a model, how much text you can send at once, and what can go wrong.

Here's what you'll learn:

- Why we use the `openai` library with a local model
- How the client works, and the shape of a Responses API request and response
- How models differ in size, speed, memory, and quality
- What tokens and the context window are
- The main parameters: `temperature`, `top_p`, `max_output_tokens`, and `reasoning`
- The kinds of errors you can get, and what to do about each

> **How to read this chapter.** It has a lot of settings and terms, so it's fine to treat it like a reference. On a first pass, follow Sections 12.2 and 12.3 closely, and skim the rest. You can come back to [Section 12.4](ch12-openai-compatible-api-basics.md#s12-4) (choosing a model) and [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6) (parameters) when you need them. The [Optional] box in [Section 12.5](ch12-openai-compatible-api-basics.md#s12-5) can be skipped.

The examples for this chapter are in `companion/ch12/`. Set it up the way [Appendix F](appendix-f-chapter-setup.md) describes. In short, open the folder in VS Code, make and activate a virtual environment, and install `requirements.txt`. Then copy `.env.example` to `.env` and pick the `.venv` Python.

The comparison example in [Section 12.4](ch12-openai-compatible-api-basics.md#s12-4) also uses `qwen3.5:2b`. If you didn't download it from the box in [Chapter 1](ch01-running-ai-on-your-computer.md), get it now by running this in a terminal:

```
ollama pull qwen3.5:2b
```

## 12.1 Why Use the openai Library for a Local Model? {#s12-1}

Let's go back to a question [Chapter 1](ch01-running-ai-on-your-computer.md) answered only briefly. Ollama has its own library, so why does this book use the one OpenAI made?

OpenAI's API has become the de facto standard for AI services. As a result, many AI servers, Ollama included, are built to understand requests in the same shape. A server that follows the same rules as the OpenAI API is called **OpenAI-compatible**.

With a compatible server, the same code runs as long as you change the address and the key when you make the client.

| | Local (the main text of this book) | Cloud ([Section 20.2](ch20-deploying-to-the-cloud.md#s20-2), [Appendix A](appendix-a-openai.md)) |
|---|---|---|
| `AI_BASE_URL` | `http://localhost:11434/v1/` | OpenAI's address |
| `AI_MODEL` | `qwen3.5:4b` | An OpenAI model name |
| `AI_API_KEY` | Any non-empty text (e.g., `ollama`) | Your account's secret key |
| Cost | Free | Charged per token |

This is why [Chapter 10](ch10-from-notebook-to-project.md) had you move these three values into `.env`. In [Chapter 20](ch20-deploying-to-the-cloud.md), when you put Library Q&A on the internet, you'll leave the code almost as it is and change the values in `.env`. (You'll see why it's "almost" in [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6) of this chapter and in [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2).) Until then, the examples are written for Ollama: values like `reasoning={"effort": "none"}` and `temperature=0` are Ollama settings, and [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2) shows how they change for OpenAI.

"Compatible" doesn't mean "exactly the same," though. Ollama supports only some of the OpenAI API's features, and even shared features sometimes behave differently in the details. You'll run into one of those differences in this chapter. For the definitive answer, always check each service's official documentation. Ollama's documentation ([docs.ollama.com](https://docs.ollama.com)) lists which OpenAI-compatible features it supports and which it doesn't.

## 12.2 Making the Client {#s12-2}

In [Chapter 10](ch10-from-notebook-to-project.md), you learned how to read settings from `.env`. This chapter has several example files, so the job of reading the settings and making the client is gathered in one place, `settings.py`. If a call fails with `APIConnectionError` or `NotFoundError` (Ollama is off, or the model isn't downloaded), look them up in [Appendix B](appendix-b-error-dictionary.md), [Section B.3](appendix-b-error-dictionary.md#sB-3).

```{.python filename="settings.py"}
"""Read the settings from .env and make one client for the whole project."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

AI_BASE_URL = os.environ["AI_BASE_URL"]
AI_MODEL = os.environ["AI_MODEL"]
AI_API_KEY = os.environ["AI_API_KEY"]

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
```

Other files bring these in with a line like `from settings import client, AI_MODEL`. You make the client once and use it in many places. It's the same idea as making the client outside `ask_ai()` in [Chapter 6](ch06-functions.md).

Check which server the client is talking to, and which models that server has.

```{.python filename="s02_client.py"}
"""Which server are we talking to, and which models does it have?"""

from settings import AI_BASE_URL, client

print("Talking to:", AI_BASE_URL)
for model in client.models.list():
    print("-", model.id)
```

```
python s02_client.py
```

```
Talking to: http://localhost:11434/v1/
- nomic-embed-text:latest
- qwen3.5:2b
- qwen3.5:4b
```

Your list depends on which models you've downloaded (for example, `nomic-embed-text` shows up here because we already had [Chapter 15](ch15-embeddings-and-rag.md)'s embedding model installed). `client.models.list()` sends the `GET /v1/models` request you saw in [Chapter 11](ch11-the-internet-and-apis.md) and turns the response into objects. The setup check cell in [Chapter 1](ch01-running-ai-on-your-computer.md) used this same feature to check whether the model was there.

## 12.3 The Shape of a Request and a Response {#s12-3}

`client.responses.create()` is the method that calls OpenAI's **Responses API**. Here are the main values you can put in a request:

| Parameter | Meaning | First used in |
|---|---|---|
| `model` | The model to use | [Chapter 1](ch01-running-ai-on-your-computer.md) |
| `input` | What to send: a single string or a list of messages | Chapters 1 and 5 |
| `instructions` | Directions for how to answer (the system prompt) | [Chapter 6](ch06-functions.md) |
| `reasoning` | The thinking mode setting | [Chapter 1](ch01-running-ai-on-your-computer.md) |
| `temperature`, `top_p`, `max_output_tokens` | How the answer gets written | [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6) |

So what's in a response? In [Chapter 9](ch09-classes.md), we said that `response` is an object of the `Response` class. You can see everything this object holds, as JSON, with `model_dump_json()`.

```{.python filename="s03_structure.py"}
"""Look inside a whole Response object."""

from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    instructions="Answer in one short sentence.",
    input="What is a library card?",
    reasoning={"effort": "none"},
)

print(response.model_dump_json(indent=2, exclude_none=True))
```

```
python s03_structure.py
```

```
{
  "id": "resp_384867",
  "created_at": 1795594828.0,
  "instructions": "Answer in one short sentence.",
  "metadata": {},
  "model": "qwen3.5:4b",
  "object": "response",
  "output": [
    {
      "id": "msg_544307",
      "content": [
        {
          "annotations": [],
          "text": "A library card is an ID that grants you access to borrowing books, media, and other resources at a public library.",
          "type": "output_text",
          "logprobs": []
        }
      ],
      "role": "assistant",
      "status": "completed",
      "type": "message"
    }
  ],
  ...
  "status": "completed",
  ...
  "usage": {
    "input_tokens": 29,
    "input_tokens_details": {
      "cached_tokens": 0
    },
    "output_tokens": 25,
    "output_tokens_details": {
      "reasoning_tokens": 0
    },
    "total_tokens": 54
  },
  ...
}
```

(The real output is longer. We kept only the parts this book uses.)

`exclude_none=True` means "leave out any fields whose value is `None` (not set)." Three parts matter here:

- `output` is the list of results the model produced. Right now there's only one item, `"type": "message"`, and the answer text is inside its `content`. It's the same spot you dug into with `requests` in [Chapter 11](ch11-the-internet-and-apis.md). In [Appendix E](appendix-e-tool-calling.md), when the AI calls a function, other kinds of items show up in this list.
- `status` tells you whether the model finished its answer. We'll come back to it in [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6).
- `usage` counts how much text went back and forth, in tokens. [Section 12.5](ch12-openai-compatible-api-basics.md#s12-5) covers this.

`output_text` was the SDK's convenience feature that gathers up the text inside this `output` ([Section 11.6](ch11-the-internet-and-apis.md#s11-6)).

## 12.4 Choosing a Model {#s12-4}

This book uses `qwen3.5:4b` as the default model, and `qwen3.5:2b` as the fallback for when things are too slow. Here's why we picked these two, based on measurements we took before writing this book. You'll also learn what to weigh when you choose a model.

### Size

The `4b` and `2b` in the model names are the number of **parameters**. They're what [Chapter 1](ch01-running-ai-on-your-computer.md) called "the numbers the model learned during training." 4b means about 4 billion, and 2b about 2 billion. In general, the more parameters a model has, the more it knows and the more accurate it is, but the more memory and time it uses.

### Speed and Memory

| | qwen3.5:4b | qwen3.5:2b |
|---|---|---|
| Download size | 3.3 GB | 2.7 GB |
| Memory while running | About 3.7–4.1 GB | About 3.2–3.5 GB |
| Generation speed (the 4-core CPU this book was tested on) | About 7–8 tokens per second | About 18 tokens per second |

2b is more than twice as fast as 4b, but it uses only about 0.5 GB less memory. It has half the parameters, so why is that?

If you only need the practical point, here it is: choose 2b for speed, never for memory. The rest of this explanation is optional.

A model file is built by deciding how big a slot to store each parameter in (a technique called **quantization**). The 4b you get from Ollama stores its numbers squeezed down small. The 2b stores them in slots about twice that size. So even with half as many numbers, each one takes up more room, and the file doesn't shrink as much as you'd expect.

Bigger slots don't make 2b any smarter than 4b. The number of parameters has a much bigger effect on answer quality, and as you'll see below, 4b gives better answers. That's why [Chapter 1](ch01-running-ai-on-your-computer.md) introduced 2b as the fix for "too slow," not for "short on memory."

### Quality

Let's ask both models the same question. (If you're using OpenAI via [Appendix A](appendix-a-openai.md).7, `qwen3.5:4b` and `qwen3.5:2b` are local Ollama models, so read the output here instead.)

```{.python filename="s04_compare_models.py"}
"""Ask two models the same question and compare speed and answers."""

import time

from openai import NotFoundError

from settings import client

QUESTION = (
    "Explain what an API is to someone who has never programmed. "
    "Use one everyday analogy. Keep it under 80 words."
)

for model in ["qwen3.5:4b", "qwen3.5:2b"]:
    start = time.time()
    try:
        response = client.responses.create(
            model=model, input=QUESTION, reasoning={"effort": "none"}
        )
    except NotFoundError:
        print(f"{model} isn't downloaded. Try: ollama pull {model}\n")
    else:
        seconds = time.time() - start
        tokens = response.usage.output_tokens
        print(f"=== {model} ({seconds:.1f}s, {tokens} tokens)")
        print(response.output_text, "\n")
```

```
python s04_compare_models.py
```

```
=== qwen3.5:4b (12.9s, 83 tokens)
Think of an API as a helpful waiter in a restaurant. You want food (the service), but you don't know how to cook it yourself. Instead, you talk to the waiter, giving them your order. The waiter goes behind the scenes to the kitchen, gets your meal prepared, and brings it back to you. You only interact with the friendly waiter, not the complicated chefs working in the dark.

=== qwen3.5:2b (95.1s, 89 tokens)
An **API** is like a digital waiter for your software. When you call an API, it's as if you're asking the waiter to fetch pizza from the oven (like Google Maps). The provider sends a request through the "order line," and upon receiving it, they cook the pizza (process data) and hand it back to you exactly as asked. This allows different computers to share data without ever talking directly to each other.
```

Both answers use a restaurant waiter, but you can see the difference. The 4b analogy holds together from start to finish. In the 2b answer, "(like Google Maps)" pops up out of nowhere next to the pizza oven, and it gets fuzzy who's ordering and who's cooking. When we were testing models, 2b also came up with tangled analogies like "your smartphone calls your bank account" and "the website and the bank are both people." The smaller the model, the more likely its explanations are to get tangled.

We ran every example in this book with 2b. They all ran to the end, but it made more mistakes in the content than 4b did. Even at `temperature=0`, it labeled a review positive and gave it a score of 1 ([Chapter 14](ch14-structured-output.md)). It also made up "e-books for up to 5 days," which isn't in the guide ([Chapter 15](ch15-embeddings-and-rag.md)).

### Switching Models Takes a While the First Time

Look at the time for 2b: 95.1 seconds. According to the table above, it should be faster than 4b. That time includes loading 2b from the disk into memory for the first time. Run the same program once more, and you get this:

```
=== qwen3.5:4b (12.8s, 84 tokens)
=== qwen3.5:2b (7.0s, 113 tokens)
```

This time, 2b is nearly twice as fast. As [Chapter 1](ch01-running-ai-on-your-computer.md) mentioned, Ollama keeps a model in memory for 5 minutes after you use it. The computer this book was tested on has 16 GB of memory, so both models stayed in memory together.

With 8 GB, the two models may not fit at the same time, so you could pay the loading time again every time you switch. Don't switch models back and forth. Pick one and stick with it.

### So How Do You Choose?

When you choose a model, think about it in this order:

1. **Does it fit on my computer?** If you don't have the memory, even the best model is no use to you.
2. **Is the wait acceptable?** For a chat service, the answer needs to start within a few seconds. Streaming in [Chapter 13](ch13-prompts-and-conversations.md) makes the wait easier to bear.
3. **Is it accurate enough for my task?** The best test is to try it with your own questions. The examples in this book were designed so that 4b is good enough.

When you need a bigger, smarter model, there are two ways to go. With 16 GB of memory or more, you can use a bigger local model like `qwen3.5:9b`. For anything bigger than that, you use a cloud API ([Appendix A](appendix-a-openai.md)).

## 12.5 Tokens and the Context Window {#s12-5}

AI models don't read and write text one letter or one word at a time. They work in pieces called **tokens**. A token can be a whole common word, or part of a word, a punctuation mark, or a space. How many tokens a piece of text becomes depends on the model.

You can measure it yourself. `usage.input_tokens` tells you how many tokens the text you sent took up. So we ask for an answer of only one token (`max_output_tokens=1`, [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6)) and look only at the count for what we sent.

> **Following along with OpenAI?** If you're running the book with OpenAI via [Appendix A](appendix-a-openai.md).7, change `max_output_tokens=1` to `16`. OpenAI's Responses API requires at least 16.

```{.python filename="s05_tokens.py"}
"""How many tokens did that take? And what happens past the limit?"""

from openai import BadRequestError

from settings import AI_MODEL, client


def count_tokens(text: str) -> int:
    response = client.responses.create(
        model=AI_MODEL,
        input=text,
        max_output_tokens=1,
        reasoning={"effort": "none"},
    )
    return response.usage.input_tokens


for text in ["Hello", "Willow Creek Library", "Les Misérables", "📚📚📚"]:
    print(f"{count_tokens(text):3} tokens: {text}")
```

```
python s05_tokens.py
```

```
 13 tokens: Hello
 16 tokens: Willow Creek Library
 16 tokens: Les Misérables
 21 tokens: 📚📚📚
```

`python s05_tokens.py` also runs the long-text test in the next subsection, so you'll see a `Too long:` line at the bottom of the output too. (That's why `BadRequestError` is imported at the top.)

The single word "Hello" is 13 tokens? That seems odd. It's because Ollama adds format tokens before and after your text when it sends it to the model, such as a marker that says "the user's words start here." So every request carries about 12 tokens by default, and what you want to look at is the difference. "Hello" is 1 token, and "Willow Creek Library" and "Les Misérables" are about 4 each.

> **[Optional] What the model actually receives.** Even if you send only `input="Hello"`, Ollama sends the model this text:
>
> ```
> <|im_start|>user
> Hello<|im_end|>
> <|im_start|>assistant
> <think>
>
> </think>
>
> ```
>
> What's between `<|im_start|>user` and `<|im_end|>` is the user's words. `<|im_start|>assistant` is a marker that means "now it's your turn to answer." The model continues writing from there.
>
> The empty `<think>` section comes from `reasoning={"effort": "none"}`. Ollama puts in a thinking section that's already closed, so the model skips thinking and goes straight to its answer. If you give `instructions=`, one more section starting with `<|im_start|>system` gets added at the very front for the instructions.
>
> These markers are where the "12 tokens by default" come from. Their exact shape is different for each model. You don't need to worry about them in your code. Ollama builds them to fit the model for you.

Compare the two titles. "Willow Creek Library" is 20 characters, and "Les Misérables" is 14. Yet they take the same number of tokens. That's because the number of tokens isn't decided by the number of characters.

During training, a model turns groups of characters it sees often into single tokens. It has seen common English words an enormous number of times, so one word is often one token.

Characters it has seen less often get split into smaller pieces. "Les Miserables," without the accent, is 3 tokens. That one é costs an extra token. Emoji take more tokens than you'd guess for the same reason. Three emoji come to about 9 tokens.

So the same message can take a different number of tokens in different languages. While writing this book, we measured "The library opens at nine." at 6 tokens. The same sentence in Spanish was 7 tokens, and in Hindi it was 15. The less a model has seen of a language, the more tokens it takes to say the same thing.

The more tokens a message takes, the faster it fills up the context window, which you'll meet below. In the cloud, they also cost more. Keep this in mind if you build a service in a language other than English. You can measure it yourself by adding sentences in your own language to the list in the code above.

English text runs roughly 1 to 1.5 tokens per word. When you need an exact request count (including the format tokens around your text), measure it with `count_tokens()` from above—keeping in mind that it sends a real API call.

### The Context Window

There's a limit to how many tokens a model can handle at once. This limit is called the **context window** (also called the **context length**). Everything has to fit inside it: the instructions, the whole conversation so far, the new question, and even the answer the model is writing.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 20, "rankSpacing": 25}}}%%
flowchart LR
    subgraph window["context window"]
        direction LR
        i["instructions"] --- m["messages<br/>so far"] --- q["new<br/>question"] --- a["answer being<br/>written"]
    end
```
*Figure 12-1: The instructions, the conversation so far, the new question, and the answer being written all have to fit in one context window.*

The `qwen3.5:4b` model itself can handle much longer text, but on a computer without a GPU, Ollama sets the default context length to 4096 tokens. That's to save memory. What happens if you go over the limit?

```{.python filename="s05_tokens.py"}
notice = "Most items can be borrowed for 21 days. " * 600

try:
    client.responses.create(
        model=AI_MODEL,
        input="Summarize this notice: " + notice,
        reasoning={"effort": "none"},
    )
except BadRequestError as error:
    print("Too long:", error)
```

```
Too long: Error code: 400 - request (6618 tokens) exceeds the available context size (4096 tokens), try increasing it
```

We repeated the same sentence 600 times and sent a request of 6618 tokens, and Ollama turned it down with a 400 error. The `openai` library turns that into a `BadRequestError`. It's good that Ollama tells you plainly, instead of quietly cutting off the beginning of your text.

> **If the error doesn't appear.** With a GPU, or with a larger context setting in Ollama, a request of 6618 tokens may succeed. Increase `600` in the code to trigger the error. OpenAI's context window is much larger too, so if you're following along with OpenAI ([Appendix A](appendix-a-openai.md).7), skip or comment out the second block to avoid spending tokens.

This limit becomes a problem in two places:

- *Long conversations*: The message list from [Chapter 5](ch05-dictionaries-and-data-structures.md) grows as the conversation goes on. 4096 tokens is roughly 3,000 words of English, so a long conversation will go over the limit sooner or later. In [Chapter 13](ch13-prompts-and-conversations.md), you'll learn how to trim off old messages.
- *Long documents*: In [Chapter 7](ch07-strings-and-files.md), you sent one page of the guide in full, but the whole guide or an entire book won't fit. In [Chapter 15](ch15-embeddings-and-rag.md), you'll learn how to cut a document into small pieces and send only the ones you need.

You can raise the context length in Ollama's settings, but not through the OpenAI-compatible API, and it uses more memory. The examples in this book are designed to work within 4096 tokens.

> **In the cloud, tokens are money.** Cloud services like OpenAI charge by the number of tokens you send and receive. Resending a whole long conversation every time means each new message costs more than the last as the conversation grows. [Appendix A](appendix-a-openai.md) covers how to work out tokens and costs.

## 12.6 The Main Parameters {#s12-6}

`create()` takes several values that control how the answer gets written. Ollama's Responses API accepts `temperature`, `top_p`, `max_output_tokens`, and `reasoning`.

### temperature: How Adventurous to Be

When a model picks the next token (often a word), it chooses from a handful of likely candidates. **temperature** sets how bold it is about that choice. At 0, it almost always picks the most likely token. The higher you go, the more often it picks less likely ones. The usual range is `0` to `2.0`, though values above about `1.5` often turn into nonsense.

```{.python filename="s06_parameters.py"}
"""Temperature: how adventurous the model's word choices are."""

from settings import AI_MODEL, client

QUESTION = "Suggest a name for the library cat. One word only."

for temperature in [0, 0, 1.0, 1.0]:
    response = client.responses.create(
        model=AI_MODEL,
        input=QUESTION,
        temperature=temperature,
        reasoning={"effort": "none"},
    )
    print(f"temperature={temperature}: {response.output_text}")
```

Running `s06_parameters.py` runs both parts of this section in order. Here is the output from the `temperature` loop:

```
temperature=0: Pip
temperature=0: Pip
temperature=1.0: Penny
temperature=1.0: Pippin
```

At `temperature=0`, it said "Pip" both times. At 1.0, it said something different each time. When you need consistent results, like checking facts or answers in a fixed format, keep it low. When you want variety, like naming things or brainstorming, set it high.

Even at 0, you can't count on getting exactly the same answer every time. So anywhere your program relies on the AI's answer, you should check it again with code, as you'll learn in [Chapter 14](ch14-structured-output.md).

**top_p** does something similar in a different way. Starting from the most likely candidate, it adds up their probabilities and keeps only the candidates up to the point where the total reaches `top_p`. Usually you adjust only one of the two, and this book uses `temperature`.

If you don't set `temperature`, each model uses its own default. For `qwen3.5:4b`, the default is 1. So you've been getting a different answer every time, even for the same question.

### max_output_tokens: A Cap on Length

**max_output_tokens** sets the most tokens the answer can use. It's a safety net against what happened in [Chapter 7](ch07-strings-and-files.md), when the model kept writing for minutes in response to an open-ended question.

```{.python filename="s06_parameters.py"}
limit = 20
response = client.responses.create(
    model=AI_MODEL,
    input="Describe Willow Creek Library in about 100 words.",
    max_output_tokens=limit,
    reasoning={"effort": "none"},
)
print(response.output_text)
print("status:", response.status)

cut_off = (
    response.status == "incomplete"
    or response.usage.output_tokens >= limit
)
print("Cut off?", cut_off)
```

```
python s06_parameters.py
```

(When you run the file, the four `temperature` lines from above print first.)

```
Nestled on the quiet shores of Willow Creek, the library offers a sanctuary of calm amidst nature
status: completed
Cut off? True
```

It got cut off mid-sentence at 20 tokens. But look at `status`. It says `completed`, as in "finished."

This is a spot where Ollama and OpenAI differ. According to the OpenAI documentation, when an answer gets cut off by `max_output_tokens`, OpenAI sets `status` to `"incomplete"`, while Ollama doesn't. So the code above works with both services by treating the answer as cut off if `status` is `"incomplete"` or if the number of tokens used reached the cap. (In the rare case where the model finishes naturally in *exactly* `limit` tokens, this check plays it safe and flags it as cut off.) It's one example of what [Section 12.1](ch12-openai-compatible-api-basics.md#s12-1) meant by "compatible, but not exactly the same."

Set the cap generously. Too low, and even good answers get cut off. If you want a short answer, it's better to set the length in the prompt, like "in one sentence," than to lower the cap. Think of the cap as a fence that keeps accidents from happening.

### reasoning: Thinking Mode

The `reasoning={"effort": "none"}` you've been using since [Chapter 1](ch01-running-ai-on-your-computer.md) turns off the model's thinking mode. As you saw in [Section 1.4](ch01-running-ai-on-your-computer.md#s1-4), `qwen3.5:4b` has thinking mode on by default, and leaving it on makes even short questions take minutes. Which values are supported depends on the service and the model. Some OpenAI models don't accept `"none"`. You'll handle that difference when you move to the cloud in [Chapter 20](ch20-deploying-to-the-cloud.md).

## 12.7 Errors and What to Do About Them {#s12-7}

You've run into a lot of errors in Chapters 8 and 11. Here are the errors the `openai` library raises, in one place.

| Exception | When | Status code | Will trying again help? |
|---|---|---|---|
| `APIConnectionError` | Can't connect to the server (Ollama is off) | None | It might |
| `APITimeoutError` | No answer within the time limit | None | It might |
| `BadRequestError` | Something's wrong with the request (it's over the context limit, for example) | 400 | Not with the same request |
| `AuthenticationError` | The key is missing or wrong (cloud) | 401 | No |
| `NotFoundError` | The model doesn't exist | 404 | No |
| `RateLimitError` | Too many requests (cloud) | 429 | It might, after a short wait |
| `InternalServerError` | Something broke inside the AI server | 5xx | It might, after a short wait |

Let's write a function that turns these errors into something a person can act on.

```{.python filename="s07_errors.py"}
"""Turn every kind of API error into a message a person can act on."""

from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    NotFoundError,
    RateLimitError,
)

from settings import AI_MODEL, client


def safe_ask(prompt: str, model: str = AI_MODEL, timeout: float = 600) -> str:
    # The same client, with a time limit for this call only.
    timed_client = client.with_options(timeout=timeout)
    try:
        response = timed_client.responses.create(
            model=model, input=prompt, reasoning={"effort": "none"}
        )
    except APITimeoutError:
        return "The AI took too long. Try a shorter question."
    except APIConnectionError:
        return "Can't reach the AI server. Is Ollama running?"
    except NotFoundError:
        return f"No model named '{model}'. Check AI_MODEL in .env."
    except AuthenticationError:
        return "The API key was rejected. Check AI_API_KEY in .env."
    except RateLimitError:
        return "Too many requests (or spend limit hit). Wait and try again."
    except BadRequestError as error:
        return f"The request was rejected: {error}"
    except APIError as error:
        return f"The AI server returned an error: {error}"
    return response.output_text
```

The function uses the one `client` from `settings.py`, as [Section 12.2](ch12-openai-compatible-api-basics.md#s12-2) recommends. The default `timeout` is 600 seconds (10 minutes), which gives slow laptops plenty of room. To give a single call its own time limit, `client.with_options(timeout=timeout)` makes a copy of the client with only that setting changed. The connection details stay the same.

The order of the `except` clauses matters. As [Section 9.4](ch09-classes.md#s9-4) showed, `APITimeoutError` is a kind of `APIConnectionError`, and Python checks `except` clauses from the top. So the more specific `APITimeoutError` goes first, or a timeout would get the message for a failed connection. The final `except APIError:` catches whatever is left, including 5xx `InternalServerError`.

```{.python filename="s07_errors.py"}
if __name__ == "__main__":
    print(safe_ask("What is a library? One sentence."))
    print(safe_ask("What is a library?", model="qwen9:99b"))
    print(safe_ask("Write a poem about libraries.", timeout=0.05))
```

```
python s07_errors.py
```

```
A library is a collection of books, manuscripts, and other media that are kept in a special building for members to borrow and read.
No model named 'qwen9:99b'. Check AI_MODEL in .env.
The AI took too long. Try a shorter question.
```

A normal answer, a missing model, and a timeout each turned into the right message. By default, the `openai` library already retries transient errors such as `APIConnectionError`, `APITimeoutError`, `RateLimitError`, and `InternalServerError` up to twice (`max_retries=2`). That's why the third call pauses briefly before returning its message. If you combine `safe_ask()` with your own retry loop from [Chapter 8](ch08-errors-and-modules.md), pass `max_retries=0` to `with_options()` so the two layers don't multiply retries.

Retry only the errors that retrying might fix, and report the rest right away. To keep examples short, Chapters 13 through 15 leave out API error handling. It comes back in [Chapter 16](ch16-turning-your-ai-into-an-api.md)'s web server, where you'll map each error to a status code.

> **Checkpoint.** This chapter had more facts than steps, so here's what to keep. Say what a token is and why the context window is limited. Know which two settings control how varied and how long an answer is. Know what kind of error you get when a request is too long. You don't need to memorize the rest. The sections are there to come back to.

## Summary

- Ollama is an OpenAI-compatible server that follows the same rules as the OpenAI API. Change the address, the model, and the key, and the same code runs in the cloud too. But what's supported and how it behaves in the details differ from service to service, so check the official documentation.
- In a response, `output` holds what the model produced, `status` says whether it finished, and `usage` holds the token counts.
- Choose a model by memory, then speed, then quality. When you switch models, the first call takes extra time to load the model.
- Tokens are the pieces a model reads and writes text in. The instructions, the whole conversation, the question, and the answer all have to fit in the context window, and going over gives you a `BadRequestError`. Without a GPU, Ollama's default limit is 4096 tokens.
- `temperature` sets how varied the answers are, and `max_output_tokens` caps how long they can be. To check whether an answer was cut off, look at both `status` and the token count.
- Each kind of error calls for a different response. Retry connection problems and timeouts, and report bad requests and missing models right away.

## Exercises

1. **How much of the context does a conversation use?** ★★☆ Using the message list approach from [Chapter 5](ch05-dictionaries-and-data-structures.md), ask three questions in a row. After each one, print `response.usage.total_tokens` alongside the 4096 limit. Watch how the token count grows as the conversation goes on.

2. **A temperature experiment.** ★★☆ Ask the same question, "Suggest a two-word name for a book club," four times each at a `temperature` of 0, 0.7, and 1.5. Then count how many different answers you got. A set from [Chapter 5](ch05-dictionaries-and-data-structures.md) lets you count them without repeats. (Use `.strip()` on each answer so extra spaces or line breaks don't count as different names.)

3. **Compare models with your own question.** ★☆☆ In the comparison program from [Section 12.4](ch12-openai-compatible-api-basics.md#s12-4), change the question to something you'd actually ask, and compare the two models. Run the program twice, and write down how the times differ between the first run and the second.
