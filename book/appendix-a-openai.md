# Appendix A: Using OpenAI

The main text of this book was written so you can follow along for free, with Ollama on your own computer. This appendix covers how to run the same code against OpenAI's cloud API. You'll need it when you put your service on the internet in [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5). It's also useful when you want to compare answers from a bigger model, or when your computer can't run the local model ([Section A.7](appendix-a-openai.md#sA-7)).

**The examples in this appendix cost money.** Set the spending limit in [Section A.2](appendix-a-openai.md#sA-2) before you run them. The examples are in `companion/appendix-a/`—set up that folder (`.venv`, `pip install -r requirements.txt`, and `.env`) the same way as in [Section 10.5](ch10-from-notebook-to-project.md#s10-5) before running them.

> This appendix was written from OpenAI's official documentation as of November 25, 2026. Screens, model names, and prices change often. If yours look different, follow OpenAI's documentation.

## A.1 Account and API Key {#sA-1}

1. Sign up for the OpenAI platform (platform.openai.com). A ChatGPT subscription and API usage are billed separately.
2. Create a new key on the **API keys** page. The key is shown only once, when you create it, so copy it right away.
3. Put the key in `.env` in `companion/appendix-a/`. Copy `.env.example` and change only the value of `AI_API_KEY`.

```
AI_BASE_URL=https://api.openai.com/v1/
AI_MODEL=gpt-6-luna
AI_EMBED_MODEL=text-embedding-3-small
AI_API_KEY=your-openai-api-key
```

The rules for handling API keys are the same as in [Section 17.5](ch17-final-project.md#s17-5):

- Keep the key only in `.env` or in the server's environment variable settings. Never paste it into code, notebooks, screenshots, or chat messages.
- Never commit `.env`.
- OpenAI's documentation recommends setting an **expiration date** when you create a key, and switching to a new key from time to time. Revoke keys you aren't using.
- If you think a key has leaked, don't hesitate. Revoke it right away and make a new one.

## A.2 Billing and Spending Limits {#sA-2}

With the API, you pay for what you use. On a new account, add a payment method under **Billing** and load a small prepaid credit balance (**Add to credit balance**—a few dollars is plenty for this book). Without credit on your account, API calls fail right away with a `429` `RateLimitError` (`insufficient_quota`).

Once billing is set up, OpenAI also gives your organization an **approved monthly usage limit**. As your usage grows, this limit goes up in steps. But that's a limit OpenAI sets, not a budget you set.

You set your own budget with a **spend limit**. There are two kinds:

| Kind | When it's reached | Use it when |
|---|---|---|
| Spend alert | Sends an alert, and keeps handling requests | You want to keep an eye on how much you spend |
| Hard spend limit | Turns down later requests with a 429 error | You want a ceiling on what you spend each month |

For the examples in this book and the public service in [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5), we recommend a **hard limit**. Here's how to set one for a project:

1. In your project settings, choose **Limits**.
2. Under **Spend**, click **Edit spend limit**.
3. Enter an amount in **Monthly spend limit**. A few dollars is plenty to start.
4. Turn on **Enforce a hard limit**.
5. Click **Save**.

Once you hit the limit, requests are turned down with a `429` error. The error code is `project_spend_limit_exceeded` (or `organization_spend_limit_exceeded` for an organization limit; `insufficient_quota` means your credit balance is empty). In the SDK, all of these show up as the `RateLimitError` from [Chapter 12](ch12-openai-compatible-api-basics.md).

[Chapter 12](ch12-openai-compatible-api-basics.md) taught you to retry this error, since it might get better after a short wait. But when you've hit a spend limit or run out of credit, retrying won't help. Check `error.code` on the `RateLimitError` object, and if it's a billing or spend-limit code, tell the user instead of retrying:

```python
# from openai import RateLimitError
except RateLimitError as error:
    if error.code in (
        "project_spend_limit_exceeded",
        "organization_spend_limit_exceeded",
        "insufficient_quota",
    ):
        print("Billing limit reached. Check your credit balance or spend limit.")
    else:
        raise  # or wait and retry, as in Chapter 12
```

According to the documentation, the limit isn't applied instantly, so the recorded spending can go a little over it.

## A.3 Switching Local Code to OpenAI {#sA-3}

Let's send the first call from [Chapter 1](ch01-running-ai-on-your-computer.md) to OpenAI.

```{.python filename="s01_first_call.py"}
"""The first call from Chapter 1, now sent to OpenAI."""

from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    input="Say hello to a new library member in one sentence.",
)
print(response.output_text)
```

```
python s01_first_call.py
```

```
Hello, and welcome to the library—we’re delighted to have you as a member!
```

The code is the same as in [Chapter 1](ch01-running-ai-on-your-computer.md). Only the settings changed. This is the payoff for using the `openai` SDK from the start and changing only `base_url` to point at Ollama. Still, a few things work differently from Ollama. Keep them in mind when you run the main text's examples against OpenAI:

- *Options.* When this book called Ollama, it added `reasoning={"effort": "none"}` and `temperature=0`. OpenAI's documentation says not to send `temperature` to some of the latest models (GPT-6.2 Astra and Sol), and the values `reasoning.effort` accepts differ from model to model. Add them only when it's Ollama, as `ai.py` does in [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2).
- *Embedding prefixes.* `search_query: ` and `search_document: ` are a rule for `nomic-embed-text` only. Don't add them for `text-embedding-3-small`.
- *A different embedding model means different vectors.* Delete the `guide_vectors.json` you saved in [Chapter 15](ch15-embeddings-and-rag.md) and make it again (the box in [Section 15.2](ch15-embeddings-and-rag.md#s15-2)).
- *The context limit.* With Ollama and no GPU, it was 4096 tokens ([Chapter 12](ch12-openai-compatible-api-basics.md)). According to the documentation, `gpt-6-luna` handles over a million tokens. You'll almost never hit the limit, but long input costs money in proportion.
- *Answers that get cut off.* When an answer is cut off by `max_output_tokens`, OpenAI sets `status` to `"incomplete"`. Ollama says `"completed"`, which is why [Chapter 12](ch12-openai-compatible-api-basics.md) taught you a check that works in both cases. That check works the same way with OpenAI.
- *Answer quality and speed.* Bigger models are generally more accurate. The request has to travel over the network, but the model runs on big computers, so it's often faster than Ollama on a minimum-spec computer.

## A.4 Tokens and Cost {#sA-4}

OpenAI charges by the number of **tokens**. A token is the unit a model reads and writes text in, and according to OpenAI's documentation, 1,000 tokens of English is roughly 750 words. In [Chapter 12](ch12-openai-compatible-api-basics.md), you saw token counts in `response.usage`. This time, let's use them to work out the cost. (If you switch to a non-reasoning model where `output_tokens_details` is `None`, check for `None` before reading `reasoning_tokens`.)

```{.python filename="s02_tokens_and_cost.py"}
"""How many tokens did one answer use, and about how much did it cost?"""

from settings import AI_MODEL, client

# Dollars per 1 million tokens, from OpenAI's pricing page.
# Check the page before you trust these numbers: prices change.
INPUT_PRICE = 0.10
OUTPUT_PRICE = 0.50

response = client.responses.create(
    model=AI_MODEL,
    input="In two sentences, why do libraries lend books for free?",
)
usage = response.usage
details = usage.output_tokens_details
reasoning = details.reasoning_tokens if details else 0

print(response.output_text)
print("Input tokens:", usage.input_tokens)
print("Output tokens:", usage.output_tokens, f"({reasoning} for reasoning)")

cost = (usage.input_tokens * INPUT_PRICE
        + usage.output_tokens * OUTPUT_PRICE) / 1_000_000
print(f"About ${cost:.6f}")
print(f"About ${cost * 1000:.2f} for 1,000 questions like this")
```

- `usage.input_tokens` is the number of tokens in what we sent (the instructions, the question, and the conversation history).
- `usage.output_tokens` is the number of tokens the model produced. That includes not only the answer you see, but also the **reasoning tokens** the model used to think before answering. Their count is listed separately, in `usage.output_tokens_details.reasoning_tokens`. You never see reasoning tokens, but they're billed as output tokens. The code reads the count with `details.reasoning_tokens if details else 0`. That's a conditional expression, `a if condition else b`, and it gives `0` when `details` is missing.
- Prices are listed as "dollars per million tokens," so you multiply the token count by the price and divide by a million. The prices in the code are the values for `gpt-6-luna` on OpenAI's pricing page on November 25, 2026.

```
python s02_tokens_and_cost.py
```

```
Libraries lend books for free because their mission is to give everyone equitable access to information, education, and culture, regardless of income. The service is usually funded through taxes, donations, and other public or community support rather than fees charged each time someone borrows a book.
Input tokens: 18
Output tokens: 102 (42 for reasoning)
About $0.000053
About $0.05 for 1,000 questions like this
```

The answer is only two sentences, yet 42 of its 102 output tokens went to reasoning. We didn't set `reasoning`, so the model thought at its default level, `medium` ([Section A.5](appendix-a-openai.md#sA-5)).

The code also works out what 1,000 questions like this would cost. Get in the habit of making a rough estimate like this before you make a service public. You can see how much you actually spent, by date, on the Usage page of the OpenAI dashboard.

## A.5 Comparing Results with a Bigger Model {#sA-5}

All through the main text, we showed you the small model's mistakes instead of hiding them. It made Mr. Darcy Elizabeth's cousin ([Section 2.6](ch02-values-and-variables.md#s2-6)) and mixed up the snake plant with the fern ([Section 17.3](ch17-final-project.md#s17-3)).

Run the same examples against OpenAI, and you can see for yourself that bigger models do better. Change that chapter's `.env` to the settings in this appendix (for Chapters 1 through 9, change the notebook's settings cell instead). Watch out for the option differences described in [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2).

There's something to compare within a single model, too. `gpt-6-luna` lets you choose how much it thinks before it answers (`reasoning.effort`). According to the documentation, it accepts values from `none` to `max`, and the default is `medium`. Let's ask the same question with three settings.

```{.python filename="s03_reasoning_effort.py"}
"""The same question with three reasoning settings."""

import time

from settings import AI_MODEL, client

QUESTION = (
    "A library lends books for 21 days and allows two renewals of "
    "21 days each. What is the longest time someone can keep a book? "
    "Answer in one sentence."
)

for effort in ["none", "low", "medium"]:
    start = time.time()
    response = client.responses.create(
        model=AI_MODEL,
        input=QUESTION,
        reasoning={"effort": effort},
    )
    seconds = time.time() - start
    details = response.usage.output_tokens_details
    reasoning = details.reasoning_tokens if details else 0
    print(f"[{effort}] {seconds:.1f}s, "
          f"{reasoning} reasoning tokens")
    print("  ", response.output_text)
```

```
python s03_reasoning_effort.py
```

```
[none] 1.3s, 0 reasoning tokens
   The longest time is 63 days: 21 days initially plus two 21-day renewals.
[low] 1.4s, 0 reasoning tokens
   The longest someone can keep the book is 63 days: the original 21 days plus two 21-day renewals.
[medium] 1.5s, 16 reasoning tokens
   The longest someone can keep the book is 63 days: 21 days plus two 21-day renewals.
```

All three settings got the right answer (63 days).

Simple arithmetic like this doesn't take much thought, so even `medium` spent only 16 reasoning tokens, and the times barely differ. On harder problems, more thinking tends to help, but the extra reasoning tokens add to the cost and the time. For work like Library Q&A in [Chapter 17](ch17-final-project.md), reading excerpts and answering briefly, `low` or even `none` may be enough. Measure like this to pick the right value for your service.

## A.6 Stateful Features {#sA-6}

In Chapters 5 and 13, you managed the message list yourself and sent all of it every time, so the AI would remember the conversation. OpenAI has features that do this job for you, on OpenAI's side. Ollama doesn't support them, which is why the main text didn't cover them.

The first is `previous_response_id`. Pass the ID of an earlier response, and OpenAI attaches the conversation up through that response for you.

```{.python filename="s04_previous_response_id.py"}
"""Let OpenAI remember the conversation with previous_response_id."""
# Ollama doesn't support this.

from settings import AI_MODEL, client

first = client.responses.create(
    model=AI_MODEL,
    input="Recommend one classic children's novel. Reply with only the title.",
)
print("First:", first.output_text)

second = client.responses.create(
    model=AI_MODEL,
    previous_response_id=first.id,
    input="Who wrote it? Reply with only the name.",
)
print("Second:", second.output_text)
```

The second question, "Who wrote it?", doesn't say what "it" is. But because `previous_response_id=first.id` connects it to the earlier conversation, the model knows it means the book from the first answer.

```
python s04_previous_response_id.py
```

```
First: Charlotte's Web
Second: E. B. White
```

The second is the **Conversations API**. You create a conversation as a single object on OpenAI's side, and keep it going by its ID. You can pick up the same conversation from another device, or on another day.

```{.python filename="s05_conversations.py"}
"""Keep a conversation on OpenAI's side with the Conversations API."""
# Ollama doesn't support this.

from settings import AI_MODEL, client

conversation = client.conversations.create()
print("Conversation:", conversation.id)

questions = [
    "Recommend one classic children's novel. Reply with only the title.",
    "Who wrote it? Reply with only the name.",
]
for question in questions:
    response = client.responses.create(
        model=AI_MODEL,
        input=[{"role": "user", "content": question}],
        conversation=conversation.id,
    )
    print("You:", question)
    print("AI:", response.output_text)
```

Notice that `s05_conversations.py` passes a one-item message list to `input=`. The Responses API accepts either a message list or a plain string.

```
python s05_conversations.py
```

```
Conversation: conv_6b096b1ca8088197844c9f4ca2d893bb0e88d8c821661547
You: Recommend one classic children's novel. Reply with only the title.
AI: Charlotte’s Web
You: Who wrote it? Reply with only the name.
AI: E. B. White
```

These features are convenient, but there are a few things to know:

- *They don't lower the cost.* According to OpenAI's documentation, even with `previous_response_id`, all the input tokens from the earlier conversation are billed as input tokens. You don't send them, but the model still reads all of them.
- *The conversation is stored at OpenAI.* [Section A.8](appendix-a-openai.md#sA-8) summarizes what OpenAI stores and for how long.
- *It's harder to move to another service.* If you manage the list yourself, as in [Chapter 13](ch13-prompts-and-conversations.md), the same approach works with any service. Code that uses stateful features runs only on OpenAI.

This is the reason this book taught you to manage conversation memory yourself. Once you understand how it works, stateful features become a convenience you can choose when you need them.

## A.7 Following the Whole Book with OpenAI {#sA-7}

If your computer can't run the local model ([Section 1.2](ch01-running-ai-on-your-computer.md#s1-2)), you can follow the book with OpenAI instead. Every question costs money, so set a hard spend limit first ([Section A.2](appendix-a-openai.md#sA-2)). With the prices in [Section A.4](appendix-a-openai.md#sA-4), a short question like the ones in this book costs a small fraction of a cent.

We ran Sections A.1 through A.6 and the finished service from [Chapter 20](ch20-deploying-to-the-cloud.md) against OpenAI. The advice in this section comes from OpenAI's documentation, and the other chapters' examples were tested only with Ollama, so some details may differ. Here's what to change.

*Chapters 1 through 9 (notebooks).* In each notebook's settings cell, use the same URL and model as `.env` in [Section A.1](appendix-a-openai.md#sA-1), and ask for your key with `getpass` from the standard library so the key is never saved inside the `.ipynb` file (following the rule in [Section A.1](appendix-a-openai.md#sA-1)):

```python
import getpass

AI_BASE_URL = "https://api.openai.com/v1/"
AI_MODEL = "gpt-6-luna"
AI_API_KEY = getpass.getpass("OpenAI API key: ")
```

When you run the cell, VS Code opens a masked input box at the top of the window where you can paste your key. It stays only in memory while the notebook is open. [Chapter 10](ch10-from-notebook-to-project.md) shows how to keep it in `.env` for `.py` projects.

*[Chapter 10](ch10-from-notebook-to-project.md) onward (`.py` files).* Put the four settings from [Section A.1](appendix-a-openai.md#sA-1) in each chapter's `.env`, instead of the Ollama values in `.env.example`.

*Options the examples send.* The examples add `reasoning={"effort": "none"}`, and some add `temperature=0`, because Ollama needs them ([Section 20.2](ch20-deploying-to-the-cloud.md#s20-2)). If a model turns one of them down with a `BadRequestError`, delete that line from the example.

*Examples that are about Ollama itself.* A few examples look at how Ollama works, so they should come out differently:

- [Section 11.6](ch11-the-internet-and-apis.md#s11-6) calls Ollama directly with `requests` (`s06_bad_request.py` hardcodes `localhost:11434`). For `s06_ollama_raw.py`, `.env` already switches the URL and key to OpenAI, though you may need to remove `"reasoning": {"effort": "none"}` depending on the model. If reasoning is on, `data["output"][0]` in the JSON response is a `reasoning` item with no `"content"` key, so find the item where `item["type"] == "message"` instead of indexing `[0]`.
- [Section 12.2](ch12-openai-compatible-api-basics.md#s12-2) should list OpenAI's models instead of the ones you downloaded.
- [Section 12.4](ch12-openai-compatible-api-basics.md#s12-4) compares two Ollama models by name. With OpenAI, those names don't exist, so the program should report both as "not downloaded."
- [Section 12.5](ch12-openai-compatible-api-basics.md#s12-5) counts tokens without Ollama's format tokens, so the numbers will likely be different. OpenAI may turn down a cap as small as `max_output_tokens=1`. And because `gpt-6-luna`'s context is far bigger than 4096 tokens, the over-the-limit example shouldn't hit a limit.
- [Chapter 15](ch15-embeddings-and-rag.md)'s prefixes are for `nomic-embed-text` only. Take them out of `embeddings.py` (set both values in `PREFIXES` to `""`), and delete `guide_vectors.json` before you run the examples again ([Section A.3](appendix-a-openai.md#sA-3)).
- Chapters 17 through 19 run before `USE_OLLAMA` is added in [Chapter 20](ch20-deploying-to-the-cloud.md), so their `ai.py` still adds Ollama's `nomic-embed-text` prefixes and options (`temperature=0`, `reasoning={"effort": "none"}`). Either remove those lines in `ai.py` or copy `settings.py` and `ai.py` from `companion/ch20/final`. In [Chapter 19](ch19-grading-comparing-and-staying-safe.md), [Section 19.2](ch19-grading-comparing-and-staying-safe.md#s19-2) and Exercise 1 compare local models (`qwen3.5:2b` and `qwen3.5:4b`) by name, so swap in two OpenAI models instead if you want to run them.
- [Appendix E](appendix-e-tool-calling.md) (`companion/appendix-e/`) sends `reasoning={"effort": "none"}` in each script that calls the AI. If your OpenAI model rejects that option, remove those lines.

[Chapter 20](ch20-deploying-to-the-cloud.md)'s finished service needs no changes. It already handles both, as [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2) explains.

One more thing will be different: the mistakes. The book shows you a small model's mistakes on purpose. A bigger model makes fewer of them, so some of the errors the text points out may not show up for you. They're still worth reading about, because every model makes mistakes sometimes, and the code that catches them works the same way.

## A.8 Where Your Data Goes {#sA-8}

With Ollama, your questions and the AI's answers never left your computer (the box in [Section 1.3](ch01-running-ai-on-your-computer.md#s1-3)). With OpenAI, they do. Each request carries your instructions, your question, any conversation history, and the text of any excerpts or files you put in the prompt. All of it travels to OpenAI's computers, and the answer comes back the same way.

What OpenAI does with that data is set by its own policy, and the policy changes. As of December 2026, OpenAI's documentation says four things that matter here:

- *Training.* Data sent to the API isn't used to train OpenAI's models unless you explicitly opt in to sharing it.
- *Retention.* By default, OpenAI keeps abuse-monitoring logs of API requests for up to 30 days. A stricter option, Zero Data Retention, exists, but OpenAI has to approve your organization first. You won't need it for the examples in this book.
- *Stored objects.* The stateful features in [Section A.6](appendix-a-openai.md#sA-6) keep conversation data on OpenAI's side on purpose. By default, the Responses API keeps its application state for 30 days, and conversation objects stay until you delete them.
- *Your own controls.* Retention settings live under **Settings** > **Organization** > **Data controls** in your OpenAI account, and the tab only appears for approved organizations.

Policies change, so read the data and privacy pages in OpenAI's documentation yourself before you put a service in front of other people.

A few habits keep you safe whatever the policy says:

- *Don't send what you wouldn't want stored elsewhere.* Passwords, API keys, health or financial details, and other people's private information don't belong in a prompt.
- *Tell your visitors.* If your service sends their text to OpenAI, say so on the page, as the box in [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2) suggests.
- *Test with made-up text.* The Willow Creek Library guide and `houseplants.txt` are fine. A real document from your life isn't a good test file.
- *Check the rules that apply to you.* If your visitors are in another country, or you handle other people's data for work, privacy laws and your employer's rules may say more than this book can.
