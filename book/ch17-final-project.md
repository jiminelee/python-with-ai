# Chapter 17: Final Project: Library Q&A

You've built the parts one at a time. In [Chapter 15](ch15-embeddings-and-rag.md), you built a RAG engine that reads the guide and answers with its sources. In [Chapter 16](ch16-turning-your-ai-into-an-api.md), you built an API server and attached a chat page to it. But the parts still work separately. The page in [Chapter 16](ch16-turning-your-ai-into-an-api.md) talked to a chatbot that knows nothing about the library, and the engine from [Chapter 15](ch15-embeddings-and-rag.md) lives only in the terminal.

Now it's time to put the parts together and finish a web service called **Library Q&A**. Ask it about the library's guide, and it answers with its sources. It answers questions about text files you upload, too. You'll finish it on your own computer, for free, with Ollama. [Chapter 18](ch18-testing-and-evaluating.md) checks that it works and answers well, and [Chapter 20](ch20-deploying-to-the-cloud.md) puts it on the internet, switching from Ollama to OpenAI mostly by changing the settings.

Here's what you'll learn:

- How to design the service
- How to build a document upload API
- How to build a question API and connect it to RAG
- How to read the new parts of the ready-made page
- How to keep it secure: API keys stay on the server, and input gets checked

The examples for this chapter are in `companion/ch17/`. The `steps/` folder holds the finished state after Sections 17.2 to 17.4 (`step2` through `step4`), and `final/` is the finished service after [Section 17.5](ch17-final-project.md#s17-5).

Every folder runs on its own, and they all use the same libraries. Open the top `companion/ch17/` folder in VS Code (not a step subfolder) and create one virtual environment there. Install the libraries once with `pip install -r final/requirements.txt` (there's no `requirements.txt` at the top of `companion/ch17/`), and every step shares that `.venv`. Copy `.env.example` to `.env` inside whichever step folder you run (see [Appendix F](appendix-f-chapter-setup.md)). Files that stay the same across steps are shown with their `final/` filename.

## 17.1 Designing the Service {#s17-1}

Before writing any code, let's lay out what we're building. Professional developers write big features down like this first, too.

**What it does**

1. When you open the page, you can ask about the Willow Creek Library's guide right away.
2. When you upload a `.txt` file of your own, you can ask about that file too.
3. It shows the sources (the section name in the guide, or the file name) along with each answer.
4. When something isn't in the documents, it says it doesn't know.
5. The files you upload are visible only to you. They aren't used to answer other visitors' questions.

**What it doesn't do**

- Sign-ups and logins
- Keep uploaded files for a long time. They disappear when the server restarts.
- Read PDF or Word files. It accepts only `.txt`.

Writing down what it doesn't do matters, too. You can finish only once you've set the boundaries.

```mermaid
flowchart TB
    P["Browser page<br/>index.html, app.js"]
    subgraph server["FastAPI server (main.py)"]
        UP["POST<br/>/documents/{session_id}"]
        SRC["POST /sources"]
        ASK["POST /ask/stream"]
        G[("Library guide vectors<br/>built at startup")]
        U[("Uploaded files' vectors<br/>one store per session_id")]
        UP --> U
        SRC --> G
        SRC --> U
        ASK --> G
        ASK --> U
    end
    AI["Ollama (local)<br/>or OpenAI (Chapter 20)"]
    P <-- "upload .txt<br/>file list" --> UP
    P <-- "question<br/>sources" --> SRC
    P <-- "question<br/>answer in pieces" --> ASK
    server <-- "text, prompt<br/>vectors, answer" --> AI
    G ~~~ AI
```
*Figure 17-1: How the service fits together. One FastAPI server sends both the page and the API. Every visitor shares the guide's vectors, while the vectors for uploaded files are kept separately for each session ID.*

The structure is the same as in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8). One server sends both the page and the API. Inside the server, there are two kinds of vector store:

- **The guide store** is built when the server starts, from the guide in `data/guide/`. Every visitor shares it.
- **Upload stores** are made when visitors upload files, one per visitor's session ID. It's the same approach as keeping a separate `Chatbot` for each session ID in [Chapter 16](ch16-turning-your-ai-into-an-api.md).

Here's where the things you've built come back:

| Part | First built in | In this chapter |
|---|---|---|
| The four settings (`.env`) | Chapters 10 and 15 | Used as is. In [Chapter 20](ch20-deploying-to-the-cloud.md), these are what you change to switch to OpenAI |
| Splitting documents, the vector store | [Chapter 15](ch15-embeddings-and-rag.md) | Adds one more function that splits a file's contents |
| The engine that answers with sources | [Chapter 15](ch15-embeddings-and-rag.md) | Searches the guide and uploaded files together |
| Pydantic request and response models | Chapters 14 and 16 | Set the shape of questions, sources, and answers |
| A dictionary per session ID, streaming responses | [Chapter 16](ch16-turning-your-ai-into-an-api.md) | Upload stores and streaming answers |
| A ready-made page, served from the same server | [Chapter 16](ch16-turning-your-ai-into-an-api.md) | Gains an upload form and a line of sources |

### A Map of the Files

This chapter has more files than any chapter so far. You've met most of them before, but here's one list to come back to. Each file has one job:

| File | Its job | From |
|---|---|---|
| `settings.py` | Reads the four settings and makes the client | [Chapter 10](ch10-from-notebook-to-project.md) |
| `ai.py` | Every call to the AI goes through here: `embed()` turns texts into vectors, and `stream_answer()` writes an answer | Chapters 13 and 15 |
| `chunking.py` | Splits text into chunks (`split_words()`, `chunk_text()`, `load_chunks()`) | [Chapter 15](ch15-embeddings-and-rag.md), plus `chunk_text()` here |
| `vector_store.py` | Holds vectors and finds the closest ones (`VectorStore`) | [Chapter 15](ch15-embeddings-and-rag.md) |
| `qa.py` | Joins search and answering. Keeps the guide's store and each visitor's store | [Chapter 15](ch15-embeddings-and-rag.md), extended here |
| `models.py` | The shapes of questions and answers (Pydantic) | Chapters 14 and 16 |
| `main.py` | The FastAPI server: the endpoints and the error replies | [Chapter 16](ch16-turning-your-ai-into-an-api.md) |
| `web/` | The page. You read it, but you don't write it | [Chapter 16](ch16-turning-your-ai-into-an-api.md) |

You don't need to hold this in your head. When the chapter mentions a function and you're not sure where it lives, look here. The files that call the AI (`ai.py`) and the files that don't (everything else) are kept apart on purpose. [Chapter 18](ch18-testing-and-evaluating.md) uses that to test the service without a real AI.

## 17.2 The Document Upload API {#s17-2}

First, let's build the part that takes a file and puts it in a vector store. This is the `steps/step2` folder.

`load_chunks()` in [Chapter 15](ch15-embeddings-and-rag.md) read the guide's files in a folder, used each file's first paragraph as its title, and split the rest into paragraphs. You don't know what shape an uploaded file will be in, so there's a separate function that uses the file name as the source and only splits up the contents.

```{.python filename="final/chunking.py"}
def chunk_text(source: str, text: str) -> list[dict]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    chunks = []
    for paragraph in text.split("\n\n"):
        for piece in split_words(paragraph.strip()):
            chunks.append({"source": source, "text": piece})
    return chunks
```

The first line turns Windows line endings (`\r\n`) into `\n`, so `.txt` files saved on Windows split into paragraphs properly. `load_chunks()` has also changed. It now separates each guide file's title from its body, then calls this function. That way, both places share the same splitting rule.

Next comes `qa.py`, the center of the service. Let's start with the part that builds the stores.

```{.python filename="final/qa.py"}
INSTRUCTIONS = (
    "You answer questions using only the document excerpts you are given. "
    "If the excerpts don't contain the answer, say you don't know. "
    "Use plain text, at most three sentences."
)

guide = VectorStore()
guide.add(load_chunks("data/guide"))
print(f"Library guide ready: {len(guide.items)} chunks")

uploads: dict[str, VectorStore] = {}
documents: dict[str, list[str]] = {}
```

- `guide` is the guide store. When the server starts, it embeds the 17 chunks fresh instead of saving `guide_vectors.json`. That way, switching embedding models in [Chapter 20](ch20-deploying-to-the-cloud.md) can't leave mismatched vectors behind. "Library guide ready: 17 chunks" shows up in the terminal.
- `uploads` holds a `VectorStore` for each visitor, keyed by session ID.
- `documents` holds the list of uploaded file names for each session ID. It's used to show the list on the page.
- `INSTRUCTIONS` is the system prompt from [Chapter 15](ch15-embeddings-and-rag.md), adjusted for documents in general. You'll use it in the next section.

Here are the functions that add a file and return the list:

```{.python filename="final/qa.py"}
def list_documents(session_id: str) -> list[str]:
    return ["Willow Creek Library guide"] + documents.get(session_id, [])


def count_uploads(session_id: str) -> int:
    return len(documents.get(session_id, []))


def add_document(session_id: str, name: str, text: str) -> int:
    chunks = chunk_text(name, text)
    if not chunks:
        return 0
    if session_id not in uploads:
        uploads[session_id] = VectorStore()
        documents[session_id] = []
    uploads[session_id].add(chunks)
    documents[session_id].append(name)
    return len(chunks)
```

- `list_documents()` puts the guide first and adds the names of the files that visitor uploaded after it. The dictionary method `get()` returns its second value (an empty list) when the key isn't there.
- `add_document()` splits up the contents, and if there are no chunks at all, it returns 0 and stops. If it's the visitor's first file, it creates their store and their list, then embeds the chunks and adds them.
- `count_uploads()` is used in [Section 17.5](ch17-final-project.md#s17-5) to limit how many files a visitor can upload.

Now for the endpoint that takes the file:

```{.python filename="steps/step2/main.py"}
@app.post("/documents/{session_id}")
def upload(session_id: str, file: UploadFile) -> Documents:
    name = file.filename or "document"
    text = file.file.read().decode("utf-8")
    add_document(session_id, name, text)
    return Documents(documents=list_documents(session_id))


@app.get("/documents/{session_id}")
def documents(session_id: str) -> Documents:
    return Documents(documents=list_documents(session_id))
```

- Until now, endpoints have taken JSON. Files don't come as JSON. They come in a different way, called **form data**. Give a parameter the type `UploadFile`, and FastAPI takes the file out of the form data and passes it in. The `python-multipart` library, which FastAPI needs to read form data, comes with `fastapi[standard]`.
- `file.filename` is the uploaded file's name. A file might not have a name, so `or "document"` gives it a default.
- `file.file.read()` reads the file's contents as bytes. According to the FastAPI documentation, in an endpoint made with `def`, this is how you read it, straight from `file.file`. With `async def`, you'd do it differently.
- `.decode("utf-8")` turns the bytes into text, the same job `encoding="utf-8"` does when you open a file.
- The session ID comes in as a path parameter.
- `GET /documents/{session_id}` uses the same address with a different method. It only returns the list of documents, and the page calls it when it opens ([Section 17.4](ch17-final-project.md#s17-4)).
- `Documents` is a small Pydantic model in `models.py` with one field (`documents: list[str]`); you'll see all four models in the next section.

Make sure `.env` is in `steps/step2` (copy `.env.example` to `.env`). Then move into `steps/step2` (since `qa.py` looks up `data/guide` relative to your current folder) and start the server:

```
cd steps/step2
fastapi dev main.py
```

Then open `http://127.0.0.1:8000/docs`. In **POST /documents/{session_id}**, click **Try it out**. You'll see a `session_id` box and a **Choose File** button for picking a file. Choose `companion/ch17/sample_documents/houseplants.txt` and run it. It's a personal note about caring for houseplants.

```
{"documents":["Willow Creek Library guide","houseplants.txt"]}
```

Run **GET /documents/{session_id}** with a different session ID (say, `alex`), and that list has only the guide. That means each visitor's files are kept separately.

## 17.3 The Question API, Connected to RAG {#s17-3}

This is `steps/step3`. Now let's have it answer questions. The difference from the engine in [Chapter 15](ch15-embeddings-and-rag.md) is that it searches two stores together.

Embedding the question separately for each store would mean doing the same work twice. So `VectorStore.search()` has been changed to take the question's vector instead of the question. And instead of dictionaries, it returns `(score, source, text)` tuples as is, the way [Section 15.3](ch15-embeddings-and-rag.md#s15-3) did.

```{.python filename="final/vector_store.py"}
def search(self, question_vector: list[float], k: int = 3) -> list[tuple]:
    scored = []
    for item in self.items:
        score = cosine_similarity(question_vector, item["vector"])
        scored.append((score, item["source"], item["text"]))
    return sorted(scored, reverse=True)[:k]
```

Here's the search function in `qa.py`:

```{.python filename="final/qa.py"}
def search(session_id: str, question: str, k: int = 3) -> list[tuple]:
    question_vector = embed([question], "query")[0]
    hits = guide.search(question_vector, k)
    if session_id in uploads:
        hits = hits + uploads[session_id].search(question_vector, k)
    return sorted(hits, reverse=True)[:k]


def sources_of(hits: list[tuple]) -> list[str]:
    sources = []
    for score, source, text in hits:
        if source not in sources:
            sources.append(source)
    return sources
```

- It embeds the question only once, to make `question_vector`. `embed()` lives in `ai.py`. It does what [Chapter 15](ch15-embeddings-and-rag.md) did: it adds the prefix the model card asks for (`"query"` means "this is a question, not a document") and asks the embedding model for a vector.
- It finds `k` chunks in the guide, and if the visitor has an upload store, it finds `k` there too and joins the two lists.
- It sorts the combined list by score and keeps only the top `k` again. The first value in each tuple is the score, so `sorted(..., reverse=True)` puts the highest scores first. That way, whichever is closer to the question, the guide or your file, wins.
- `sources_of()` collects the source names without repeats.

The function that writes the answer is almost the same as in [Chapter 15](ch15-embeddings-and-rag.md). The difference is that it doesn't return the answer all at once. It yields each piece.

```{.python filename="final/qa.py"}
def answer_stream(question: str, hits: list[tuple]) -> Iterator[str]:
    excerpts = "\n\n".join([f"[{source}]\n{text}" for _, source, text in hits])
    prompt = f"Document excerpts:\n\n{excerpts}\n\nQuestion: {question}"
    for piece in stream_answer(INSTRUCTIONS, prompt):
        yield piece
```

In the list comprehension, `_` is a throwaway variable name for the score, which this line doesn't use. `stream_answer()` lives in `ai.py`, where every call to the AI is gathered. It's 29 lines combining [Chapter 15](ch15-embeddings-and-rag.md)'s `embed()` and [Chapter 13](ch13-prompts-and-conversations.md)'s streaming call:

```{.python filename="final/ai.py"}
"""Every call to the AI goes through this file."""

from collections.abc import Iterator

from settings import AI_EMBED_MODEL, AI_MODEL, client

# nomic-embed-text's model card asks for these prefixes (Chapter 15).
PREFIXES = {"query": "search_query: ", "document": "search_document: "}


def embed(texts: list[str], kind: str) -> list[list[float]]:
    texts = [PREFIXES[kind] + text for text in texts]
    response = client.embeddings.create(model=AI_EMBED_MODEL, input=texts)
    return [item.embedding for item in response.data]


def stream_answer(instructions: str, prompt: str) -> Iterator[str]:
    stream = client.responses.create(
        model=AI_MODEL,
        instructions=instructions,
        input=prompt,
        temperature=0,
        reasoning={"effort": "none"},
        stream=True,
    )
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta
```

Keeping every AI call in this one file pays off twice. [Chapter 18](ch18-testing-and-evaluating.md) can swap in a fake client for fast tests, and [Chapter 20](ch20-deploying-to-the-cloud.md) can switch from Ollama to OpenAI by editing only `settings.py` and `ai.py`.

Next, let's set the shape of the requests and responses:

```{.python filename="final/models.py"}
"""What the API accepts and returns."""

from pydantic import BaseModel, Field


class Question(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=1, max_length=1000)


class Sources(BaseModel):
    sources: list[str]


class Answer(BaseModel):
    answer: str
    sources: list[str]


class Documents(BaseModel):
    documents: list[str]
```

And add three endpoints:

```{.python filename="final/main.py"}
@app.post("/sources")
def sources(request: Question) -> Sources:
    hits = search(request.session_id, request.question)
    return Sources(sources=sources_of(hits))


@app.post("/ask")
def ask(request: Question) -> Answer:
    hits = search(request.session_id, request.question)
    answer = ""
    for piece in answer_stream(request.question, hits):
        answer += piece
    return Answer(answer=answer, sources=sources_of(hits))


@app.post("/ask/stream", response_class=StreamingResponse)
def ask_stream(request: Question) -> Iterator[str]:
    hits = search(request.session_id, request.question)
    for piece in answer_stream(request.question, hits):
        yield piece
```

- `/sources` only searches, and returns the list of sources. It embeds the question, but it doesn't ask the chat model to write an answer, so it finishes quickly. The page in the next section calls this first, so it can show where the answer was found while you wait for the answer itself.
- `/ask` collects the whole answer and hands it back as JSON, along with the sources. It's handy from `/docs` or from other programs. A loop takes the pieces the generator produces and joins them together.
- `/ask/stream` sends the answer piece by piece. The page uses this one.

You may have noticed that the page runs the same search twice for each question: once in `/sources` and once in `/ask/stream`. Each search embeds the question again. We could save that work, but then the two requests would have to share their results, and the code would get harder to follow. Embedding one question takes far less time than writing an answer, so we keep each endpoint simple and let it do its own search.

Stop `step2` with **Ctrl+C**, make sure `.env` is in `steps/step3` (copy `.env.example` to `.env`), move into `step3`, and start the server:

```
cd ../step3
fastapi dev main.py
```

(From `companion/ch17`, run `cd steps/step3` instead.) You can try `/sources`, `/ask`, and `/ask/stream` from `/docs`. To keep the results in one place, we sent the same requests to `/ask` with a short script. Sam (`sam`) uploaded `houseplants.txt`, and Alex (`alex`) didn't upload anything.

```
ask [sam] How often should I water the fern?
  -> {'answer': 'You should water the fern every Monday and Thursday. It is located by the window but should not receive direct afternoon sun. Too much water can cause its leaves to turn yellow.', 'sources': ['houseplants.txt']} (9.3s)
ask [sam] How long can I borrow a book?
  -> {'answer': 'Most items can be borrowed for 21 days. You may renew them if available. The library will email you when the item is ready.', 'sources': ['Borrowing and Renewals']} (5.8s)
ask [alex] How often should I water the fern?
  -> {'answer': 'The provided document excerpts do not contain information about watering plants. They only discuss borrowing rules, late fees, and holds at Willow Creek Library. Therefore, I do not know how often you should water a fern based on this text.', 'sources': ['Borrowing and Renewals']} (7.7s)
ask [sam] Can I bring my dog to the library?
  -> {'answer': 'The provided excerpts do not mention any rules regarding bringing pets or dogs to the library. Therefore, I do not know if you can bring your dog based on this text alone.', 'sources': ['Library Cards', 'Borrowing and Renewals', 'Lost and Found']} (6.6s)
```

(The numbers in parentheses are how long each answer took to arrive, measured on a 4-core computer with no GPU.)

- Sam's question about the fern was answered from Sam's file, and the source is `houseplants.txt`.
- When the same Sam asks about the loan period, the answer comes from the guide. Of the two stores, it picked the one closer to the question.
- Alex asked the same question about the fern, but got "I don't know." Sam's file isn't used for Alex's questions. Point 5 of the design holds.
- For a question nothing covers, like the one about dogs, it said it doesn't know.

The small model's mistakes show up again here. Look at the last sentence of the first answer: "Too much water can cause its leaves to turn yellow." In the note, that's about the snake plant, not the fern.

The answer about borrowing wanders off, too. Its last sentence, about an email when the item is ready, comes from the rule about holds, which nobody asked about. This is why we show the sources along with the answers ([Section 15.6](ch15-embeddings-and-rag.md#s15-6)).

> **It Takes Longer on a Minimum-Spec Computer**
>
> The times above were measured on a 4-core CPU. On a computer at the minimum spec, with 8 GB of RAM and no GPU, a question with a long prompt, as in RAG, can take 20 to 60 seconds before the first word appears. It's slow, but it isn't broken. The page in the next section shows the sources and "Writing an answer..." first, so the wait is less frustrating.

## 17.4 Finishing the Page {#s17-4}

This is `steps/step4`. As in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8), the page in `web/` comes ready-made. It's the chat page from [Chapter 16](ch16-turning-your-ai-into-an-api.md) with two new parts: a **Documents** section where you upload files, and a line of sources below each answer. Let's read only what's new.

Here's `index.html`:

```{.html filename="final/web/index.html"}
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Library Q&amp;A</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <main>
    <h1>Library Q&amp;A</h1>
    <p class="note">Ask about the Willow Creek Library guide
      (a fictional library) or about your own .txt files.</p>

    <section id="upload">
      <h2>Documents</h2>
      <ul id="documents"></ul>
      <form id="upload-form">
        <input id="file" type="file" accept=".txt">
        <button type="submit">Upload</button>
      </form>
      <p id="upload-status"></p>
    </section>

    <section id="chat">
      <h2>Questions</h2>
      <div id="messages"></div>
      <form id="chat-form">
        <input id="question" type="text" maxlength="1000"
               placeholder="Ask a question" autocomplete="off">
        <button type="submit">Ask</button>
      </form>
    </section>
  </main>
  <script src="app.js"></script>
</body>
</html>
```

`<section>` divides the page into chunks. The top chunk holds the list of documents and the upload form, and the bottom one holds the questions. The new thing is the box for choosing a file, `<input type="file" accept=".txt">`. `accept` makes only `.txt` files show up in the window for choosing a file. But a user can still pick some other file, so the real check has to happen on the server ([Section 17.5](ch17-final-project.md#s17-5)).

The `&amp;` in the title is how you write the `&` character in HTML.

At the very end of `main.py`, there's the same line as in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8), which sends the page's files:

```{.python filename="final/main.py"}
# The page: index.html, style.css, and app.js (Section 17.4).
app.frontend("/", directory="web")
```

The JavaScript is in `app.js`. You don't need to write any of it, but it's worth knowing which endpoint each part calls:

| When you... | The page calls | The function on the server |
|---|---|---|
| Open the page | `GET /documents/{session_id}` | `documents()` |
| Click **Upload** | `POST /documents/{session_id}`, with the file as form data | `upload()` |
| Click **Ask** | `POST /sources` first, then `POST /ask/stream` | `sources()`, then `ask_stream()` |

Two places in `app.js` connect straight to the Python you wrote, so let's look at them. First, the upload:

```{.javascript filename="final/web/app.js"}
async function uploadFile(event) {
  // ...
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  // ...
  uploadButton.disabled = true;
  try {
    const response = await fetch("/documents/" + sessionId, {
      method: "POST",
      body: formData,
    });
    const data = await response.json();
    if (!response.ok) {
      const msg = typeof data.detail === "string"
        ? data.detail : "Invalid file.";
      uploadStatus.textContent = "Upload failed: " + msg;
      return;
    }
    // ...
  } catch (error) {
    uploadStatus.textContent = "Upload failed. Please try again.";
  } finally {
    uploadButton.disabled = false;
  }
}
```

- `formData.append("file", ...)` puts the chosen file in the form data under the name `"file"`. That name has to match `file`, the name of the parameter in `upload(session_id: str, file: UploadFile)`. Change one without the other, and FastAPI answers with a 422.
- If the server turns the upload down (`response.ok` is false), the page shows `data.detail`. That's the `detail` you write in an `HTTPException`. So the reasons you write in Python in [Section 17.5](ch17-final-project.md#s17-5) are exactly what visitors read on the page.
- `try` and `catch` in JavaScript work like `try` and `except` in Python. If the server doesn't answer at all, or answers with something that isn't JSON, `catch` shows a message instead of leaving the page stuck on "Reading the file...".

Second, the question:

```{.javascript filename="final/web/app.js"}
async function askQuestion(event) {
  // ...
  askButton.disabled = true;
  // ...
  const body = { session_id: sessionId, question: question };

  try {
    const found = await postJson("/sources", body);
    const data = await found.json();
    if (!found.ok) {
      const msg = typeof data.detail === "string"
        ? data.detail : "Invalid request.";
      bubble.textContent = "Sorry: " + msg;
      return;
    }
    addBubble("sources", "Sources: " + data.sources.join(", "));
    bubble.textContent = "Writing an answer...";

    const response = await postJson("/ask/stream", body);
    if (!response.ok) {
      const problem = await response.json();
      const msg = typeof problem.detail === "string"
        ? problem.detail : "Invalid request.";
      bubble.textContent = "Sorry: " + msg;
      return;
    }
    // ...
  } catch (error) {
    bubble.textContent = "Something went wrong. Please try again.";
  } finally {
    askButton.disabled = false;
  }
}
```

- `body` has the same keys as the `Question` model: `session_id` and `question`.
- The page asks `/sources` first, which only searches and answers quickly, and shows the sources right away. Then it reads `/ask/stream` piece by piece, the same way the chat page in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8) did. That's why both endpoints exist.
- If `/sources` turns the question down (a busy model, for example), or if `/ask/stream` rejects a bad request before streaming starts, the bubble shows the server's reason, the same way the upload does. Without the `response.ok` check, the raw error text would be printed as if it were the AI's answer.
- The **Ask** button is turned off while you wait, and `finally` turns it back on when it's done. It runs even after `return`. The **Upload** button works the same way, so a double click can't send the file twice.

Stop `step3` with **Ctrl+C**, make sure `.env` is in `steps/step4` (copy `.env.example` to `.env`), move into `step4` (so `main.py` finds `web/` and `data/guide`), and start the server:

```
cd ../step4
fastapi dev main.py
```

(From `companion/ch17`, run `cd steps/step4` instead.) Then open `http://127.0.0.1:8000`.

![Figure 17-2: The page when it first opens. The only item under Documents is the Willow Creek Library guide.](assets/ch17/fig17-2-start.png)\
*Figure 17-2: The page when it first opens. The only item under Documents is the Willow Creek Library guide.*

We uploaded `houseplants.txt` and asked two questions. Figure 17-3 and the output below come from the finished version in `final/`. In `step4`, the source name still ends in `.txt`; [Section 17.5](ch17-final-project.md#s17-5) drops it.

![Figure 17-3: The page after uploading houseplants.txt and asking two questions. The sources appear with each answer.](assets/ch17/fig17-3-chat.png)\
*Figure 17-3: The page after uploading houseplants.txt and asking two questions. The sources appear with each answer.*

```
When is the library closed?
The library is closed on Sundays and January 1. It is also closed outside of its Monday through Saturday operating hours.
Sources: Opening Hours, Lost and Found

Who waters my plants when I travel?
Your neighbor Robin waters your fern and basil when you travel. The snake plant can wait until you return home.
Sources: houseplants
```

The library question was answered from the guide, and the plant question from the uploaded file. The help desk that said the library is open on Sunday afternoons in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8) now gets it right: the library is closed on Sundays and on January 1.

### If You Get Stuck

This chapter uses every part you built in the earlier chapters. That also means there are more places to get stuck. Here are the problems people run into most.

*The server stops with `KeyError: 'AI_BASE_URL'` (or another variable name) right after it starts.* You haven't copied `.env.example` to `.env` inside the folder you're running (`steps/step2`, `step3`, `step4`, or `final`). Copy it and start the server again.

*The server stops with a `NotFoundError` right after it starts.* If the last line in the terminal looks like this, you haven't downloaded the embedding model yet:

```
openai.NotFoundError: Error code: 404 - model 'nomic-embed-text' not found
```

The server embeds the guide when it starts ([Section 17.2](ch17-final-project.md#s17-2)). So you need the embedding model, not only the chat model. Run `ollama pull nomic-embed-text` in a terminal and start the server again. Also check the spelling of `AI_EMBED_MODEL` in `.env`.

*The server stops with `APIConnectionError: Connection error.` right after it starts.* Either Ollama is off, or `AI_BASE_URL` in `.env` is wrong. Start Ollama and try again ([Appendix B](appendix-b-error-dictionary.md)).

*The server takes a long time to start.* Wait until "Library guide ready: 17 chunks" shows up in the terminal. That's the time it takes to embed the 17 chunks of the guide. On a minimum-spec computer, it can take 20 to 60 seconds.

*I asked a question and got "Sorry: The AI isn't answering."* The server is running, but it can't reach Ollama. Check that Ollama is still running ([Appendix B](appendix-b-error-dictionary.md); [Section 17.5](ch17-final-project.md#s17-5) shows where this message comes from).

*I asked a question and got "Something went wrong. Please try again."* The page didn't get an answer from the server. Look at the server's terminal. You can find the cause on the last line of the error ([Appendix B](appendix-b-error-dictionary.md)).

*The upload ends with "Upload failed: ..."* Read the reason that follows. It was caught by one of the checks in [Section 17.5](ch17-final-project.md#s17-5). The `step4` folder doesn't have those checks yet.

*I restarted the server, and my uploaded files are gone.* That's normal. Uploaded files are kept only in memory ("What it doesn't do" in [Section 17.1](ch17-final-project.md#s17-1)).

The service works locally now. Before you share it with anyone else, the last section adds the security checks it needs.

## 17.5 Security: Keep API Keys on the Server, Check the Input {#s17-5}

When you're the only one using it, on your own computer, you only have to watch out for yourself. Once it's on the internet, there's no telling who will send what. Here are two things to take care of before you go public.

### Keep the API Key on the Server

When you use OpenAI in [Chapter 20](ch20-deploying-to-the-cloud.md), you'll have an API key. The key is both a password and a credit card. Anyone who has it can call the AI at your expense.

- *Keep the key only in the server's settings.* On your own computer, that means the `.env` file. In the cloud, it means that service's environment variable settings. Keeping settings out of your code and in `.env`, starting in [Chapter 10](ch10-from-notebook-to-project.md), was for exactly this moment.
- *Never commit `.env`.* Check that `.env` is listed in `companion`'s `.gitignore`. A key uploaded to GitHub by mistake can end up in someone else's hands within minutes. If that happens, revoke that key right away and make a new one.
- *Never send the key to the browser.* Anyone can open a JavaScript file in their browser and read it. Putting a key in `app.js` is the same as publishing it. In our setup, the browser calls only our server, and the server calls the AI. The key never leaves the server. That was one of the reasons, back in [Section 16.1](ch16-turning-your-ai-into-an-api.md#s16-1), for having a separate server.

### Check Everything That Comes In

The upload in `steps/step4` takes anything. It takes a PDF, and it takes a huge file. When we actually uploaded a text file of about 112 KB (20,000 words), the server spent 75 seconds tied up embedding 1,150 chunks. If someone keeps uploading big files, the service slows down, and in the cloud, it costs money too.

`final` checks what comes in. First, it sets the limits as named values:

```{.python filename="final/main.py"}
MAX_FILE_BYTES = 20_000  # about 3,000 words
MAX_DOCUMENTS = 5  # per visitor, not counting the library guide
MAX_SESSION_ID = 100
```

A 20 KB file (about 3,000 words) took about 13 seconds on the same computer. That's a wait users can live with. (Python lets you put underscores in big numbers like `20_000` to make them readable.) These values should fit your own service. There's no single right answer.

The upload endpoint changes like this:

```{.python filename="final/main.py"}
@app.post("/documents/{session_id}")
def upload(session_id: str, file: UploadFile) -> Documents:
    if len(session_id) > MAX_SESSION_ID:
        raise HTTPException(status_code=400, detail="Session ID too long.")
    name = file.filename or ""
    if not name.lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Upload a .txt file.")
    if count_uploads(session_id) >= MAX_DOCUMENTS:
        raise HTTPException(status_code=400, detail="Too many documents.")
    data = file.file.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise HTTPException(status_code=413, detail="The file is too big.")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Save the file as UTF-8.")
    if add_document(session_id, name[:-4], text) == 0:
        raise HTTPException(status_code=400, detail="The file is empty.")
    return Documents(documents=list_documents(session_id))


@app.get("/documents/{session_id}")
def documents(session_id: str) -> Documents:
    return Documents(documents=list_documents(session_id))
```

It checks one thing at a time, and if there's a problem, it turns the upload down with an `HTTPException` and a reason:

- If the session ID is too long, it says no.
- If the name doesn't end in `.txt`, it says no. (`endswith()` is another string method, like the ones in [Chapter 7](ch07-strings-and-files.md). It's `True` when the string ends with the text you give it.) It doesn't trust the page's `accept` alone. `lower()` from [Chapter 7](ch07-strings-and-files.md) makes `NOTES.TXT` count too.
- If the visitor has already uploaded five files, it says no.
- `file.file.read(MAX_FILE_BYTES + 1)` reads only one byte more than the limit. If what it read is longer than the limit, the file is too big. This way, the handler never holds more than the limit in memory, and it can still tell that the file was too big. It's the last line of defense, though, not the first. The server has already received the upload by the time this code runs, so a production service also caps upload size at the web server or reverse proxy. 413 is the status code for "what you sent is too big."
- If the file can't be read as UTF-8, you get a `UnicodeDecodeError`. The code catches it with `try` and `except` and says no.
- If the contents are empty, it says no. The name with `.txt` taken off (`name[:-4]`) becomes the source name.

To try the `final/` version yourself, stop `step4` with **Ctrl+C** and return to `companion/ch17` (run `cd ..` twice from `steps/step4`). Make sure `.env` is in `final/`, then start the server:

```
cd final
fastapi dev main.py
```

We sent some bad files on purpose:

```
upload a .pdf: 400 {"detail":"Upload a .txt file."}
upload 40 KB: 413 {"detail":"The file is too big."}
upload empty: 400 {"detail":"The file is empty."}
upload Latin-1: 400 {"detail":"Save the file as UTF-8."}
empty question: 422 {"detail":[{"type":"string_too_short","loc":["body","question"], ...}]}
```

We didn't write a separate check for the empty question on the last line. The `Field(min_length=1, max_length=1000)` in the `Question` model blocked it. The question length is capped at 1,000 characters for the same reason. A very long question can go over the context limit or drive up costs.

Let's double-check the safeguards on the page, too. The user's questions, the file names, and the AI's answers all go in with `textContent`. Even if an uploaded file contains `<script>`, it won't run ([Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8)).

### When the AI Doesn't Answer

The checks so far look at what visitors send. But the AI can fail too. Ollama might stop while the server is running, and in [Chapter 20](ch20-deploying-to-the-cloud.md), OpenAI will turn requests down once you reach your spending limit.

In [Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4), the chat server caught these errors with `try` and `except`. Here, three endpoints return normal responses after calling the AI: the upload, `/sources`, and `/ask`. (`/ask/stream` calls the AI too, but FastAPI has already sent its `200` by the time the generator runs, so a handler can't turn its errors into 503 or 504 replies.) Instead of repeating the same `except` clauses in each endpoint, `final` tells FastAPI once what to do with each error.

The top of `final/main.py` imports `Request`, `JSONResponse`, and `RateLimitError` (along with `APIConnectionError` and `APITimeoutError`) for these handlers:

```{.python filename="final/main.py"}
def error_reply(status_code: int, detail: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": detail})


@app.exception_handler(APITimeoutError)
def ai_too_slow(request: Request, error: APITimeoutError) -> JSONResponse:
    return error_reply(504, "The AI took too long.")


@app.exception_handler(APIConnectionError)
def ai_not_answering(
    request: Request, error: APIConnectionError
) -> JSONResponse:
    return error_reply(503, "The AI isn't answering.")


@app.exception_handler(RateLimitError)
def ai_over_limit(request: Request, error: RateLimitError) -> JSONResponse:
    return error_reply(429, "The AI is over its limit. Try again later.")
```

`@app.exception_handler(APITimeoutError)` reads like `@app.post`: "when an `APITimeoutError` escapes from any endpoint, call this function." The function gets the request and the error, and returns the reply to send. `error_reply()` builds that reply. `JSONResponse` sends a dictionary as JSON with the status code you choose, in the same shape as the replies from `HTTPException`. So the page can show `data.detail` here, too.

- The status codes are the ones from [Section 16.4](ch16-turning-your-ai-into-an-api.md#s16-4): 504 when the AI took too long, and 503 when it isn't answering. FastAPI picks the handler for the most specific kind of error, so a timeout gets 504 even though it's also a kind of `APIConnectionError`.
- `RateLimitError` is the 429 error from [Section 12.7](ch12-openai-compatible-api-basics.md#s12-7). Ollama never sends it, but OpenAI does when you've hit your spending limit ([Section 20.3](ch20-deploying-to-the-cloud.md#s20-3)). Without this handler, the visitor would only see "Internal Server Error."
- An answer that's already streaming can't change its status code, because the reply has already started. If the AI stops in the middle of `/ask/stream`, the page shows "Something went wrong. Please try again."

> **This Service Doesn't Have Logins Yet**
>
> The session ID is a random ID the browser made with `crypto.randomUUID()` ([Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8)). Nobody can guess someone else's, but it isn't a real login. And anyone who knows the address can send questions. In the cloud, every question costs money. That's why, in [Chapter 20](ch20-deploying-to-the-cloud.md), you'll make sure to set a cap on what you can spend.
>
> There's one more thing. The vectors for uploaded files pile up in the server's memory. Each visitor is limited to five files, but there's no limit on the number of visitors. The free server in [Chapter 20](ch20-deploying-to-the-cloud.md) has only 512 MB of memory. This server uses about 90 MB when it starts, so there's room at first, but if hundreds of people upload files, it could run out. Luckily, the free server clears its memory every time it goes to sleep ([Section 20.3](ch20-deploying-to-the-cloud.md#s20-3)). To build a service that lots of people use, you'd need to add logins, limits on how often people can send requests, and a way to clear out old uploads. [Chapter 21](ch21-from-here-to-production.md) comes back to this.

That's the working service, running for free with a local model and checked against bad input. You've built a real AI web service in Python—congratulations. Before you share it with anyone else, though, you need to know you can trust it. Chapters 18 and 19 show you how to test it, measure how well it answers, and check how it holds up against tricks.

## Summary

- Before writing the code for a big feature, write down what it will do and what it won't.
- Files come as form data. In FastAPI, you take them as a parameter of type `UploadFile`, and in a `def` endpoint you read them with `file.file.read()`. The name of the parameter must match the name the page uses for the file.
- The service searches the guide store that everyone shares together with each visitor's own upload store, and answers from the chunks with the highest scores.
- Showing the sources first and then streaming the answer makes the wait less frustrating, even on a slow computer.
- The `detail` in an `HTTPException` is what visitors read on the page when something is turned down. Write it for them.
- Keep API keys only in the server's settings. Never put them in your code, on GitHub, or in the browser.
- Check everything that comes in. Put limits on the kind, size, encoding, and number of files, and on the length of questions.

## Exercises

1. **Accept Markdown files too.** ★☆☆ Let users upload `.md` files as well as `.txt`. Drop the extension from the source name. Change the page's `accept` in `index.html` too, the way you changed the heading in [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8).

2. **Delete my files.** ★★☆ Add `POST /documents/{session_id}/clear`, which makes the server forget every file that visitor uploaded. The guide should stay. Try it from `/docs`: upload a file, clear, and check the list with `GET /documents/{session_id}`.

3. **A question log.** ★★☆ After `/ask/stream` finishes, print one line in the server's terminal with how long it took (using `time.time()`), the question, and the sources. For example: `[5.0s] Is there Wi-Fi? -> ['Wi-Fi', 'Borrowing and Renewals']`. (Hint: `import time`, save `start = time.time()` at the top of `ask_stream()`, and put the `print()` right after the `for` loop—it runs once the last piece is yielded.) Real services use logs like this to see which questions are slow and which ones they can't answer.
