# Chapter 15: Embeddings and RAG

The library chatbot in [Chapter 13](ch13-prompts-and-conversations.md) confidently said you can borrow a book for two weeks. The real rule is 21 days. You could turn a few facts, like opening hours or events, into Python functions that the AI can call (as [Appendix E](appendix-e-tool-calling.md) shows). But most of a library's rules are hard to turn into functions.

How many days does the library keep lost items? When does it accept donations? What's the Wi-Fi password? Information like this usually lives in writing, in a guide for visitors.

The goal is to have the AI read the library's guide and answer from it. You can't stuff the whole guide into every request, though. So you find only the parts related to the question and hand those over. This approach is called **RAG**, short for retrieval-augmented generation. The name says what it does: find the material (retrieval), add it to the prompt (augmented), and have the model write the answer (generation).

Here's what you'll learn:

- What the AI doesn't know, and why
- How embeddings turn the meaning of text into numbers
- How to search by similarity
- How to split documents into chunks
- How to build a small vector store
- How to build a document Q&A engine that shows its sources

The examples for this chapter are in `companion/ch15/`. Set up the folder (`.venv`, `requirements.txt`, and `.env`) as [Appendix F](appendix-f-chapter-setup.md) describes. Make sure Ollama is running too, since this chapter uses both a chat model and an embedding model.

The Q&A engine you build here becomes the heart of the final project in [Chapter 17](ch17-final-project.md).

## 15.1 What the AI Doesn't Know {#s15-1}

First, let's ask about the library without giving the AI any documents.

```{.python filename="s01_what_ai_does_not_know.py"}
"""Ask about Willow Creek Library without giving the AI any documents."""

from settings import AI_MODEL, client

response = client.responses.create(
    model=AI_MODEL,
    input="At Willow Creek Library, how long can I borrow a book? "
    "Answer in one sentence.",
    temperature=0,
    reasoning={"effort": "none"},
)
print(response.output_text)
```

```
python s01_what_ai_does_not_know.py
```

```
The borrowing period for books at Willow Creek Library is typically two weeks, though this may vary slightly depending on the specific type of material or current library policies.
```

It said "typically two weeks." That's wrong, but you can't blame the model. Willow Creek Library was made up for this book, so the model has never learned anything about it. It built a plausible answer from general knowledge, something like "libraries usually lend books for two or three weeks."

There are two big kinds of things an AI model doesn't know:

- *Anything that happened after it was trained.* A model learns from text up to a certain point in time. It doesn't know about rules that changed or news that came out after that.
- *Your own data that was never made public.* A company's internal documents, the menu at your shop, and our library's guide aren't in its training data.

There are two ways to deal with this. One is to train the model again on your own data. That takes a lot of money and time, and it's beyond the scope of this book.

The other is to hand the model the material it needs along with the question. Remember [Section 13.1](ch13-prompts-and-conversations.md#s13-1), where you put the facts about Story Time in the prompt and the model wrote an accurate notice? RAG is a way of doing that automatically.

The trouble is deciding which material to hand over. If the guide runs to hundreds of pages, you can't put it all in. As you saw in [Chapter 12](ch12-openai-compatible-api-basics.md), the local model's context is 4096 tokens, and going over gives you an error. So you need to pick only the parts whose meaning is close to the question. The tool for that is embeddings.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 20, "rankSpacing": 25}}}%%
flowchart TB
    subgraph prep["Prepare once"]
        direction LR
        G["Library guide<br/>(data/guide/*.txt)"] --> CH["Split into<br/>chunks"] --> E1["Embed<br/>search_document:"] --> VS[("Vector store<br/>guide_vectors.json")]
    end
    subgraph find["Every question: search"]
        direction LR
        Q["Question"] --> E2["Embed<br/>search_query:"] --> S["Find the 3<br/>closest chunks"]
    end
    subgraph answer["Every question: answer"]
        direction LR
        P["Prompt =<br/>excerpts + question"] --> M["Chat model"] --> A["Answer + sources"]
    end
    prep -- "vectors" --> find
    find -- "3 excerpts" --> answer
```
*Figure 15-1: The flow of RAG: prepare the guide once, then for every question search for the closest chunks and send them to the model to answer.*

## 15.2 Embeddings: Turning Meaning into Numbers {#s15-2}

An **embedding** is text turned into a list of numbers. That list of numbers is called a **vector**. The key point is that text with similar meaning turns into similar numbers. Take the two sentences "How long can I borrow a book?" and "Most items can be borrowed for 21 days." They have almost no words in common, but their vectors are close to each other.

To make vectors, you need a separate **embedding model**. A chat model writes text, and an embedding model turns text into numbers. This book uses `nomic-embed-text`. It's small and fast, and it uses only about 0.3 GB of memory. Even loaded alongside the chat model, it runs on an 8 GB computer.

Download the model in the terminal:

```
ollama pull nomic-embed-text
```

(If you're following the book with OpenAI via [Appendix A](appendix-a-openai.md).7, skip this command and set `AI_EMBED_MODEL=text-embedding-3-small` in `.env`.)

### Adding a Fourth Setting

In [Chapter 10](ch10-from-notebook-to-project.md), you put three connection settings in `.env`. The embedding model's name stays out of your code for the same reason, so switching services later won't require code changes. In `companion/ch15/.env`, there is a fourth setting for the embedding model:

```
AI_BASE_URL=http://localhost:11434/v1/
AI_MODEL=qwen3.5:4b
AI_EMBED_MODEL=nomic-embed-text
AI_API_KEY=ollama
```

`settings.py` gets one more line too:

```{.python filename="settings.py"}
"""Read the settings from .env. Chapter 15 adds AI_EMBED_MODEL."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

AI_BASE_URL = os.environ["AI_BASE_URL"]
AI_MODEL = os.environ["AI_MODEL"]
AI_EMBED_MODEL = os.environ["AI_EMBED_MODEL"]
AI_API_KEY = os.environ["AI_API_KEY"]

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
```

### Follow the Rules on the Model Card

Every model comes with a description called a **model card**. On Ollama's website, it's the model's page. It says what the model is for and how you're supposed to use it. Get in the habit of reading the model card before you use a new model.

The model card for `nomic-embed-text` has an important rule. You have to put a **task prefix** in front of your text:

- Put `search_document: ` in front of the documents you'll search.
- Put `search_query: ` in front of the user's question.

The model was trained this way, so search works properly only with the prefixes. Leave them off, and you won't get an error, but the results quietly get worse. Mistakes like that are hard to track down. That's why the prefixes get added in one function and nowhere else. Everywhere else, the code only says whether the text is a question or a document.

```{.python filename="embeddings.py"}
"""Turn text into vectors with the embedding model."""

from settings import AI_EMBED_MODEL, client

# nomic-embed-text's model card asks for these prefixes.
PREFIXES = {"query": "search_query: ", "document": "search_document: "}


def embed(texts: list[str], kind: str) -> list[list[float]]:
    prefix = PREFIXES[kind]
    response = client.embeddings.create(
        model=AI_EMBED_MODEL,
        input=[prefix + text for text in texts],
    )
    return [item.embedding for item in response.data]
```

- `PREFIXES` is a dictionary that holds the prefix for each kind of text. Since the prefixes live in this one place, switching to a different embedding model means changing only this line.
- `client.embeddings.create()` is the call that makes embeddings. It uses the same `client` as the `client.responses.create()` you've been using for chat. Pass several pieces of text to `input=` as a list, and it converts them all at once.
- The results are in `response.data`, one for each piece of text, in the order you passed them. Each one's `.embedding` is a list of numbers.
- The function returns a list of vectors, meaning a list of lists of numbers, so its return type is `list[list[float]]`.

Here's what a vector looks like.

```{.python filename="embeddings.py"}
if __name__ == "__main__":
    vectors = embed(["How long can I borrow a book?"], "query")
    vector = vectors[0]
    print(len(vector), "numbers")
    print([round(number, 3) for number in vector[:5]], "...")
```

```
python embeddings.py
```

```
768 numbers
[0.044, 0.032, -0.197, -0.036, -0.005] ...
```

`round(number, 3)` rounds a number to three digits after the decimal point. To keep things readable, we printed only the first five numbers, rounded.

One question turned into 768 numbers. None of the numbers means anything a person can read on its own. What matters is how the numbers relate to each other. In the next section, let's measure how close two vectors are.

> **Use the same model for both.** Documents and questions must be turned into vectors with the same embedding model. Each model makes its numbers in its own way, so vectors from different models can't be compared. If you change the embedding model, you have to rebuild all the document vectors you've stored, too.

## 15.3 Similarity Search {#s15-3}

You measure how close two vectors are with **cosine similarity**. The result is a single number between -1 and 1, and the bigger it is, the closer the vectors are.

Think of a vector as an arrow drawn on paper. The two-number vector `[1, 0]` is an arrow pointing right, and `[0, 1]` is one pointing up. Embedding vectors have 768 numbers, so you can't draw them, but the idea is the same. Cosine similarity scores how closely two arrows point in the same direction.

The function that works out this score lives in `embeddings.py`, next to `embed()`. It's a math formula turned into code, so you don't need to understand everything in it right now. To follow this chapter, it's enough to know that you put in two vectors and get back a score.

```{.python filename="embeddings.py"}
def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum([x * y for x, y in zip(a, b)])
    length_a = sum([x * x for x in a]) ** 0.5
    length_b = sum([y * y for y in b]) ** 0.5
    if length_a == 0 or length_b == 0:
        return 0.0
    return dot / (length_a * length_b)
```

> **For the curious: reading the function.** It uses only syntax from [Chapter 4](ch04-lists-and-loops.md). `zip(a, b)` pairs up the numbers in the same positions of the two vectors, and multiplying each pair and adding them all up with `sum()` gives `dot`. `length_a` and `length_b` are the lengths of the two arrows (`** 0.5` is the square root). Dividing `dot` by the two lengths takes length out of the picture and leaves only the direction. `nomic-embed-text` vectors already have a length of 1, so `dot` alone would give the same value, but the function does the division anyway so it works with any embedding model.

Use this function to compare an arrow pointing right, `[1, 0]`, with several other arrows.

```{.python filename="s03_arrows.py"}
"""Cosine similarity on tiny two-number vectors (arrows on paper)."""

from embeddings import cosine_similarity

right = [1, 0]
print(f"{cosine_similarity(right, [2, 0]):.3f}  same direction")
print(f"{cosine_similarity(right, [1, 1]):.3f}  a little apart")
print(f"{cosine_similarity(right, [0, 1]):.3f}  at a right angle")
print(f"{cosine_similarity(right, [-1, 0]):.3f}  opposite")
```

```
python s03_arrows.py
```

```
1.000  same direction
0.707  a little apart
0.000  at a right angle
-1.000  opposite
```

- Arrows that point the same way score 1. `[2, 0]` is twice as long as `[1, 0]`, but it points the same way, so it scores 1. Length doesn't count. Only direction does.
- Spread them apart a little, and the score drops below 1. `[1, 1]` points halfway between right and up, so it scores 0.707.
- At a right angle, the score is 0. Pointing in opposite directions, it's -1.

An embedding model makes vectors that point in more similar directions the more similar the text's meaning is. So a high cosine similarity means the meanings are close.

Now let's compare one question with four sentences and line them up from closest in meaning to farthest.

```{.python filename="s03_similarity.py"}
"""Which sentence is closest in meaning to the question?"""

from embeddings import cosine_similarity, embed

question = "Can I keep my book for longer?"
sentences = [
    "You can renew most items twice online.",
    "Story Time is for children ages 2 to 5.",
    "The network name is WillowCreek-Guest.",
    "Library cards must be renewed every three years.",
]

question_vector = embed([question], "query")[0]
sentence_vectors = embed(sentences, "document")

scored = []
for sentence, vector in zip(sentences, sentence_vectors):
    scored.append((cosine_similarity(question_vector, vector), sentence))

for score, sentence in sorted(scored, reverse=True):
    print(f"{score:.3f}  {sentence}")
```

Each score and its sentence are paired up as a `(score, sentence)` tuple and put in a list. As you learned in [Chapter 5](ch05-dictionaries-and-data-structures.md), sorting a list of tuples sorts by the first value. With `reverse=True`, the highest scores come first.

```
python s03_similarity.py
```

```
0.676  Library cards must be renewed every three years.
0.621  You can renew most items twice online.
0.503  Story Time is for children ages 2 to 5.
0.378  The network name is WillowCreek-Guest.
```

```mermaid
flowchart LR
    Q(["Question:<br/>Can I keep my book for longer?"])
    Q -- "0.676" --> A["Library cards must be renewed every three years."]
    Q -- "0.621" --> B["You can renew most items twice online."]
    Q -- "0.503" --> C["Story Time is for children ages 2 to 5."]
    Q -- "0.378" --> D["The network name is WillowCreek-Guest."]
```
*Figure 15-2: How similar the question is to each of the four sentences. The sentence about renewing library cards comes first, and the sentence about renewing loans, which is the real answer, comes second.*

The Wi-Fi and Story Time sentences sank to the bottom. So far, so good.

But first place is wrong. The answer to "Can I keep my book for longer?" is "You can renew most items twice online." Yet "Library cards must be renewed every three years" scored higher. "For longer" and "renewed every three years" probably both looked like they were about extending a period of time.

Embedding search catches meaning pretty well, but it isn't perfect. So RAG usually doesn't hand over only the single closest piece. It hands over several. In this example, handing over the top two would have included the right sentence. The Q&A engine in this chapter hands over three.

## 15.4 Splitting Documents into Chunks {#s15-4}

Now let's work with the real guide. `companion/ch15/data/guide/` holds the Willow Creek Library's guide for visitors, in nine files, one per topic. Here's what one file looks like:

```
Borrowing and Renewals

Most items can be borrowed for 21 days. You can borrow up to 10 items at a time.

You can renew most items twice online, unless someone else has placed a hold on them.

...
```

The first line is the title, and below it come paragraphs separated by blank lines.

There are two reasons to cut documents into small pieces instead of embedding each one whole:

- *Search gets more accurate.* If one file covers borrowing, renewals, overdue items, and holds, a single vector blurs all those meanings together. A paragraph is about one thing, so it can be matched against a question more precisely.
- *The pieces fit within the limits.* An embedding model can read only so much at once, too. For `nomic-embed-text`, it's 2048 tokens (under Ollama's default settings). And the pieces you find go into the chat model along with the question, and the chat model's limit is 4096 tokens. The pieces have to be small for several of them to fit together.

A piece cut out like this is called a **chunk**, and the cutting is called **chunking**. We'll cut our guide paragraph by paragraph, and label each chunk with the section it came from (the file's title). That title later becomes the answer's **source**.

`load_chunks()` is the longest function you've read so far, so here's its plan first. For each file in the folder, it does this:

1. Read the whole file.
2. Split it into paragraphs at the blank lines.
3. Take the first paragraph as the title. That's the chunk's source.
4. For every other paragraph, cut it into pieces of at most 200 words, and make one chunk per piece.

The helper `split_words()` does the cutting in step 4. Read it first, then `load_chunks()` with the plan beside it.

```{.python filename="chunking.py"}
"""Split the library guide into small, labeled pieces."""

from pathlib import Path


MAX_WORDS = 200


def split_words(text: str, max_words: int = MAX_WORDS) -> list[str]:
    words = text.split()
    pieces = []
    for start in range(0, len(words), max_words):
        pieces.append(" ".join(words[start:start + max_words]))
    return pieces


def load_chunks(folder: str) -> list[dict]:
    chunks = []
    for path in sorted(Path(folder).glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if not paragraphs:
            continue
        if len(paragraphs) == 1:
            title = path.stem
            body = paragraphs
        else:
            title = paragraphs[0]
            body = paragraphs[1:]
        for paragraph in body:
            for piece in split_words(paragraph):
                chunks.append({"source": title, "text": piece})
    return chunks
```

There are a few new things here:

- `Path(folder).glob("*.txt")` finds every file in the folder whose name ends in `.txt` (`*` means "any characters"). `Path` comes from the `pathlib` module that's built into Python, and it's a tool for working with file paths. For now, think of it as "a way to get the list of files in a folder." Wrapping it in `sorted()` reads the files in order of their names (01, 02, ...).
- `path.read_text(encoding="utf-8")` does what `open()` and `read()` did in [Chapter 7](ch07-strings-and-files.md), in one step.
- `text.split("\n\n")` splits the text into paragraphs at the blank lines. The `if p.strip()` in the list comprehension throws away empty pieces.
- `path.stem` is the filename without its `.txt` extension. When a file has only one paragraph, `load_chunks()` uses `path.stem` as the fallback title so the paragraph stays in the body.
- Give `range()` three numbers, as in `range(0, len(words), max_words)`, and it counts by skipping ahead by the third number. With 450 words, it gives 0, 200, and 400. `split_words()` cuts out 200 words at each of those positions. Our guide's paragraphs are short, so nothing gets cut. This is a safety measure for [Chapter 17](ch17-final-project.md), when readers upload long documents.

Run it.

```{.python filename="chunking.py"}
if __name__ == "__main__":
    chunks = load_chunks("data/guide")
    print(len(chunks), "chunks")
    for chunk in chunks[:3]:
        print(f"[{chunk['source']}] {chunk['text']}")
    longest = max([len(chunk["text"].split()) for chunk in chunks])
    print("Longest chunk:", longest, "words")
    print(len(split_words("word " * 450)), "pieces from 450 words")
```

```
python chunking.py
```

```
17 chunks
[Borrowing and Renewals] Most items can be borrowed for 21 days. You can borrow up to 10 items at a time.
[Borrowing and Renewals] You can renew most items twice online, unless someone else has placed a hold on them.
[Borrowing and Renewals] Willow Creek Library does not charge late fees. If an item is more than 14 days overdue, you can't borrow anything new until you return it.
Longest chunk: 31 words
3 pieces from 450 words
```

The guide became 17 chunks. `max()` ([Chapter 4](ch04-lists-and-loops.md)) found the word count of the longest chunk: only 31 words, far below the limit. The fake 450-word paragraph got cut into three pieces.

> **There's no single right chunk size.** Make chunks too small, and they lose their context. Cut out "It is also closed on January 1." on its own, and you can't tell what's closed. Make them too big, and search gets blurry and prompts get long. This book goes with "one paragraph, at most 200 words." Real services try several sizes—and often let neighboring chunks overlap slightly so sentences at the boundary aren't cut off from their context—and measure which works best.

## 15.5 A Simple Vector Store {#s15-5}

Once you've made a vector for every chunk, you only need to embed the question each time one comes in. Something that keeps chunks and their vectors together and searches them for you is called a **vector store**. Real services sometimes use a database built for this, but for a guide our size, a single list is plenty. Let's build one with the classes you learned in [Chapter 9](ch09-classes.md).

```{.python filename="vector_store.py"}
"""A tiny vector store: a list of chunks with their embeddings."""

import json

from chunking import load_chunks
from embeddings import cosine_similarity, embed


class VectorStore:
    def __init__(self):
        self.items = []

    def add(self, chunks: list[dict]) -> None:
        if not chunks:
            return
        # Add the section title, so "The main entrance has a ramp"
        # is easier to find as part of "Accessibility".
        texts = [chunk["source"] + ": " + chunk["text"] for chunk in chunks]
        vectors = embed(texts, "document")
        for chunk, vector in zip(chunks, vectors):
            self.items.append({
                "source": chunk["source"],
                "text": chunk["text"],
                "vector": vector,
            })

    def search(self, question: str, k: int = 3) -> list[dict]:
        question_vector = embed([question], "query")[0]
        scored = []
        for item in self.items:
            score = cosine_similarity(question_vector, item["vector"])
            scored.append((score, item["source"], item["text"]))
        best = sorted(scored, reverse=True)[:k]
        return [
            {"score": score, "source": source, "text": text}
            for score, source, text in best
        ]

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(self.items, file)

    def load(self, path: str) -> None:
        with open(path, encoding="utf-8") as file:
            self.items = json.load(file)
```

Here are the methods, one at a time:

- `add()` embeds a batch of chunks all at once and stores them in `self.items`. They're documents, so it passes `"document"`.
- `search()` embeds the question as a `"query"`, scores every chunk against it, and returns the `k` chunks with the highest scores. It's the same tuple sorting as in [Section 15.3](ch15-embeddings-and-rag.md#s15-3). Before handing them back, it turns them into dictionaries again, so you can get at values by name, as in `hit["source"]`.
- `save()` and `load()` write and read JSON, as you learned in [Chapter 7](ch07-strings-and-files.md). Embedding takes time, so you keep the vectors in a file once you've made them and reuse them.

Look at the part of `add()` with the comment. Before embedding a chunk, it puts the section title in front, like `"Accessibility: The main entrance has a ramp, ..."`. At first, we embedded the paragraphs without their titles. Then, for the question "Can I use a wheelchair here?", the accessibility paragraph didn't even make the top three. The paragraph says "ramp" and "elevators," and nothing close to "wheelchair."

Adding the title moved it up to first place. The title filled in context you couldn't get from the chunk alone. The `text` that gets stored is the original paragraph, so the title doesn't show up twice when the chunk is handed to the model later.

The `from chunking import load_chunks` at the top is used in the part that runs below. Let's put the whole guide into the store, save it to a file, and search it.

```{.python filename="vector_store.py"}
if __name__ == "__main__":
    store = VectorStore()
    store.add(load_chunks("data/guide"))
    store.save("guide_vectors.json")
    print(len(store.items), "chunks stored")

    for hit in store.search("Is there a password for the internet?"):
        print(f"{hit['score']:.3f} [{hit['source']}] {hit['text'][:60]}")
```

```
python vector_store.py
```

```
17 chunks stored
0.728 [Wi-Fi] Free Wi-Fi is available throughout the library. The network 
0.602 [Borrowing and Renewals] You can renew most items twice online, unless someone else h
0.596 [Borrowing and Renewals] E-books and audiobooks are available through the library app
```

The question was "Is there a password for the internet?"

The word "internet" doesn't appear anywhere in the guide. Even so, the Wi-Fi paragraph comes first with 0.728, well ahead of second and third place. That's because the search went by meaning, not by words. You should also see a new `guide_vectors.json` file in the same folder. Open it, and it's full of numbers.

## 15.6 AI Practice: A Document Q&A Engine That Shows Its Sources {#s15-6}

Now it's time to put all the pieces together. (If a call fails because the embedding model isn't downloaded, run `ollama pull nomic-embed-text` and check [Appendix B](appendix-b-error-dictionary.md), [Section B.3](appendix-b-error-dictionary.md#sB-3).) When a question comes in, the engine answers it in this order:

1. Find the three chunks in the vector store that are closest to the question.
2. Put the chunks it found into the prompt, along with their sources.
3. Use the instructions to say "answer only from the excerpts you're given, and if the answer isn't there, say you don't know."
4. Hand back the answer along with a list of sources.

```{.python filename="rag.py"}
"""Answer questions from the library guide, and show the sources."""

from pathlib import Path

from chunking import load_chunks
from settings import AI_MODEL, client
from vector_store import VectorStore

INSTRUCTIONS = (
    "You are the help desk at Willow Creek Library. "
    "Answer using only the guide excerpts you are given. "
    "If the excerpts don't contain the answer, say you don't know "
    "and suggest asking the front desk. Use plain text, at most two sentences."
)


def build_store(vectors_path: str = "guide_vectors.json") -> VectorStore:
    store = VectorStore()
    if Path(vectors_path).exists():
        store.load(vectors_path)
    else:
        store.add(load_chunks("data/guide"))
        store.save(vectors_path)
    return store


def answer(store: VectorStore, question: str) -> dict:
    hits = store.search(question, k=3)
    excerpts = "\n\n".join(
        [f"[{hit['source']}]\n{hit['text']}" for hit in hits]
    )
    prompt = f"Guide excerpts:\n\n{excerpts}\n\nQuestion: {question}"
    response = client.responses.create(
        model=AI_MODEL,
        instructions=INSTRUCTIONS,
        input=prompt,
        temperature=0,
        reasoning={"effort": "none"},
    )
    sources = []
    for hit in hits:
        if hit["source"] not in sources:
            sources.append(hit["source"])
    return {"answer": response.output_text, "sources": sources}
```

- `INSTRUCTIONS` is a system prompt of the kind you learned about in [Chapter 13](ch13-prompts-and-conversations.md). It sets the role, the rules, and the format of the answer. The rule that matters most is "if you don't know, say so and suggest the front desk."
- `build_store()` reads the saved vector file if there is one, and if not, builds the vectors and saves them. `Path(vectors_path).exists()` checks whether that file exists. Thanks to this check, the guide doesn't get embedded again on subsequent runs. The flip side is that the program doesn't detect changes to the guide files. If you edit the guide or change `AI_EMBED_MODEL`, delete `guide_vectors.json` so it gets built again. Vectors from a different model don't match the new model's question vectors, and the search quietly goes wrong.
- `answer()` joins the chunks it found into `excerpts`, each one under a `[source]` line. It puts the excerpts and the question in the prompt together, and since this is work with facts, like sorting and extraction, it uses `temperature=0`.
- The list of sources is filtered with `if hit["source"] not in sources`, so the same section doesn't show up twice.
- The function returns the answer and the sources as a dictionary. How to show them on the screen is up to whoever calls it. The final project in [Chapter 17](ch17-final-project.md) uses this dictionary as is.

Ask five questions. The last one has no answer in the guide.

```{.python filename="rag.py"}
if __name__ == "__main__":
    store = build_store()
    questions = [
        "How long can I borrow a book?",
        "Can I renew a book more than once?",
        "What's the Wi-Fi password?",
        "When does the Book Club meet?",
        "Can I bring my dog to the library?",
    ]
    for question in questions:
        result = answer(store, question)
        print("Q:", question)
        print("A:", result["answer"])
        print("Sources:", ", ".join(result["sources"]))
        print()
```

```
python rag.py
```

```
Q: How long can I borrow a book?
A: Most items can be borrowed for 21 days. You can renew them if they are not marked as non-renewable.
Sources: Borrowing and Renewals

Q: Can I renew a book more than once?
A: Yes, you can renew most items twice online unless someone else has placed a hold on them. If you need help with your specific item, please ask the front desk.
Sources: Borrowing and Renewals, Library Cards

Q: What's the Wi-Fi password?
A: There is no password for the free Wi-Fi network. Please ask the front desk if you need further assistance.
Sources: Wi-Fi, Borrowing and Renewals, Accessibility

Q: When does the Book Club meet?
A: The Book Club meets on the first Thursday of every month at 18:30.
Sources: Events, Donations

Q: Can I bring my dog to the library?
A: I do not know if you can bring your dog to the library based on the provided excerpts. Please ask the front desk for more information.
Sources: Library Cards, Borrowing and Renewals, Lost and Found
```

The "two weeks" from [Section 15.1](ch15-embeddings-and-rag.md#s15-1) is now "21 days." The answers about renewals, the Wi-Fi, and the Book Club follow the guide too. And for the question about dogs, which the guide doesn't cover, the model didn't make anything up. It said it doesn't know and suggested asking the front desk.

The chatbot in [Chapter 13](ch13-prompts-and-conversations.md) got the same kind of instructions and still made up "two weeks, one renewal." The difference wasn't the instructions. It was the source material. Give a model something to read, and it reads it and answers from it.

Also notice how long this run takes. The excerpts make the prompt longer, so each answer takes longer than usual to appear. On a computer at the minimum spec (8 GB of RAM, no GPU), each question can take 20 to 60 seconds. It's slow, but it isn't stuck, so give it time.

### It's Not Perfect

Two things fall short.

First, the second sentence of the first answer isn't in the guide. There's no rule anywhere that says "You can renew them if they are not marked as non-renewable." The first sentence is right, but the small model wanted to fill out two sentences and tacked on something plausible. We tried adding "don't add anything that isn't in the excerpts" to the instructions, and got the same result.

Second, the list of sources includes sections that weren't actually used in the answer, like "Donations" for the Book Club question. Even the dog question printed three unrelated sections, though the AI rightly said it didn't know. Our code shows the chunks it handed to the model as the sources. It doesn't tell you which chunks the model actually used.

This is where showing sources earns its keep. Users don't have to take the answer on faith. They can open the sources and check.

RAG cuts down on made-up answers a lot, but it doesn't get rid of them. Bigger models and cloud APIs make mistakes like these less often. When you turn this engine into a web service in [Chapter 17](ch17-final-project.md), you'll show the sources on the screen as well.

> **Checkpoint.** [Chapter 17](ch17-final-project.md) puts this engine inside a web service, so check that the idea is clear. Put the steps of RAG in order: cut the guide into chunks, embed them, embed the question, find the closest chunks, and send them to the AI along with the question. Say why the answer lists its sources. Run `rag.py` and read which sections it found. If one of these still feels shaky, reread Sections 15.3 to 15.6 first.

## Summary

- AI models don't know about things that happened after they were trained, or about your own data that was never made public. RAG solves this by finding material related to the question and putting it in the prompt.
- An embedding is text turned into a list of numbers (a vector). Text with similar meaning turns into vectors that are close together. The embedding model's name goes in a fourth setting, `AI_EMBED_MODEL`.
- Read the model card and follow its rules. `nomic-embed-text` needs `search_query: ` in front of questions and `search_document: ` in front of documents, and that happens in one function only.
- You measure how close two vectors are with cosine similarity. Sorting `(score, text)` tuples with `reverse=True` puts them in order from closest to farthest.
- Search isn't perfect, so hand over several chunks. Putting the title in front of each chunk improves search.
- Cut documents into small chunks before embedding them, and save the vectors to a file to reuse them.
- Showing the sources along with the answer lets users check the answer.

## Exercises

1. **What if you leave out the prefixes?** ★★☆ Write a separate function that embeds text without the prefixes, and score the chunks directly with `cosine_similarity()` (the way [Section 15.3](ch15-embeddings-and-rag.md#s15-3) did, without modifying `guide_vectors.json`) so neither the chunks nor the questions have prefixes. Then, for two questions, compare the top chunk and its score with and without the prefixes. The questions are "Can I reserve a book that is checked out?" and "Do you have parking?" What's different?

2. **Screening out questions the guide doesn't cover.** ★★☆ If the closest chunk scores below 0.65, don't call the AI. Answer "I couldn't find that in the guide." instead. Test it with three questions: "Is there a password for the internet?", "Do you have parking?", and "Can kids join any events?" Look at the results, and think about why it's hard to settle on a single cutoff score.

3. **A library help desk that keeps answering.** ★☆☆ Write a program that keeps taking questions with `input()` and shows each answer with its sources. It ends when the user enters a blank line.
