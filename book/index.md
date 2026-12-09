If you've used an AI chat tool, you've probably wondered how it works, and whether you could make something like it yourself. You can, and you don't need to be a programmer yet.

This book starts from zero, with the very first line of Python. By the end, you'll have built a web service where an AI reads your documents and answers questions about them, and you'll know how to put it on the internet. You won't spend weeks on syntax before the AI shows up, either. You'll make your first AI call at the end of [Chapter 1](ch01-running-ai-on-your-computer.md), and from [Chapter 2](ch02-values-and-variables.md) on, every new piece of Python comes with an AI example.

> **At a glance.** You'll build a web service where an AI answers questions about your documents. You need a Windows or Mac computer with 8 GB of memory and no graphics card. Everything is free until [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5), which is optional.

## Who This Book Is For

- You've never programmed before. You don't need any math or computer background.
- You've used AI chat tools, and now you want to build something that uses AI yourself.
- You like to learn by reading and trying things on your own. Every example runs on your own computer.

## What You'll Build

By the end of the book, you'll have a web service called Library Q&A. It reads a library's guide for visitors and answers questions about it, and it tells you which part of the guide each answer came from. You can also upload your own documents and ask questions about those.

Along the way, you'll build:

- A chatbot that asks the AI your questions and remembers the conversation
- An extractor that turns the AI's answers into data your program can use
- A chat page that runs in the browser, and the server behind it

Every example is set in the same library, the Willow Creek Library. Its book list, members, loan records, and visitor guide grow from chapter to chapter. The library and its guide are fictional. They were made up for this book and have nothing to do with any real library.

## It Won't Cost You Anything

The AI in this book runs on your own computer. You'll use a free program called **Ollama** to download and run openly available AI models. You don't need an account, an API key, or a credit card, and your questions and answers never leave your computer.

There's exactly one place where money comes in. In [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5), when you put the finished service on the internet, you'll switch the AI over to a cloud service (OpenAI), which charges for what you use. That section is optional. Everything you built up to that point keeps working on your own computer. [Appendix A](appendix-a-openai.md) covers cloud API accounts, pricing, and spending limits.

From the start, the code is written so it can move to the cloud. The same code talks to a local model and to a cloud model, and switching between them is a matter of changing a few settings. You'll see how in Chapters 12 and 20.

## What You Need

You need a computer with at least 8 GB of memory (16 GB is better), 15 GB of free disk space, and Windows 11 or macOS 14 or later. [Section 1.2](ch01-running-ai-on-your-computer.md#s1-2) has the full table and shows you how to check.

Linux users can follow along too; the setup steps in [Chapter 1](ch01-running-ai-on-your-computer.md) focus on Windows and macOS.

You don't need a graphics card. Every example runs all the way through on the minimum setup, though it may be slow. A short answer can take 10 to 30 seconds. When the AI has to read documents first, the first word can take 20 to 60 seconds to appear. If things feel too slow, [Chapter 1](ch01-running-ai-on-your-computer.md) shows you how to switch to a faster model.

You'll install Python, VS Code, and Ollama together in [Chapter 1](ch01-running-ai-on-your-computer.md), so there's nothing to set up ahead of time. You do need an internet connection for the downloads and for installing libraries. [Chapter 11](ch11-the-internet-and-apis.md) (a public book-search API) and [Chapter 20](ch20-deploying-to-the-cloud.md) (deploying) use it too, but the AI itself runs offline.

## What This Book Covers, and What It Doesn't

There are two kinds of "AI books." Some teach you how to build AI models. Others teach you how to build programs that use models other people have already made. Think of the difference between designing a car engine and building a useful car around one. This book is the second kind.

You'll learn:

- Python, from the basics up to projects made of several files
- How to call an AI model from your code: chatting, remembering the conversation, and getting answers back as structured data
- How to make the AI answer from your own documents (RAG), and what embeddings are
- How to spot a small model's mistakes and catch them with code
- How to build a web service that uses AI, and how to put it online

You won't learn:

- **How AI models work inside.** No Transformers, algorithms, or math.
- **How to train a model.** No training data, fine-tuning, or deep learning tools like PyTorch.
- **How to benchmark models.** You will learn how to check that your own service gives good answers (Chapters 14, 18, and 19), but not how to compare models on research benchmarks.
- **Mobile apps or web page design.** You'll build the server in Python. The web pages come ready-made, and you'll learn to find your way around them and change their words and colors, but the book doesn't teach HTML or JavaScript.
- **Advanced Python.** Features you don't need for a first web service—like `async` and `await`, metaclasses, `lambda`, dataclasses, regular expressions, and writing your own decorators (beyond one short optional example in [Section 16.2](ch16-turning-your-ai-into-an-api.md#s16-2))—are left out. The book uses only the syntax the service needs. [Chapter 21](ch21-from-here-to-production.md) points to where to go next.

If you'd like to build models yourself, a book on machine learning or deep learning is a good next step once you've finished this one. The Python you learn here carries straight over. And having used real models, mistakes and all, will help you see why they're built the way they are.

## How to Read This Book

The book has four parts, with a chapter before them to get you set up and a chapter after them to wrap up.

| Part | Chapters | What you'll do |
|---|---|---|
| Getting started | 1 | Set up your computer and make your first AI call |
| Part 1 | 2–9 | Learn the basics of Python in VS Code notebooks |
| Part 2 | 10–11 | Organize code into real project files and call APIs on the internet |
| Part 3 | 12–15 | Get serious with AI APIs: conversations, structured output, and document search (RAG) |
| Part 4 | 16–20 | Build a web service, test it, and put it online |
| Wrapping up | 21 | Look at what it takes to turn it into a real, production service |

Each chapter builds on the ones before it, so if you're new to programming, read them in order. Every chapter follows the same pattern: what you'll learn, the main text, a summary, and exercises. After the last chapter come seven appendices. [Appendix E](appendix-e-tool-calling.md) is an optional side trip into tool calling, where the AI asks your code to run a function. You can read it any time after [Chapter 14](ch14-structured-output.md), and nothing in the main text depends on it.

Most chapters end their main text with an **AI Practice** section, where you put the chapter's ideas to work with the AI. In Part 4, the whole chapter is hands-on. The one exception is [Chapter 21](ch21-from-here-to-production.md), which has no code or exercises. It's a map of where to go next.

Here's what you'll see along the way:

- **Code and output.** The block right under a piece of code shows what happens when you run it. Every piece of code in this book was actually run, and the output is what came out (with long error tracebacks shortened to the lines that matter).
- **AI answers change every time.** Ask an AI the same question twice and you'll get slightly different answers. If your results don't match the book, that's normal. The book also shows the AI's wrong answers instead of hiding them. Learning to notice and guard against them is part of what you're here for.
- **(error on purpose)** marks code that's supposed to fail, so you can practice reading error messages.
- **Boxes** start with a bold title. They hold fixes for common problems, background worth knowing, and things to watch out for.
- **Sections marked [Optional]** can be skipped without losing track of later chapters.
- **Exercise answers** are in [Appendix C](appendix-c-exercise-answers.md). Each chapter has three exercises, rated from ★☆☆ (a quick review) to ★★★ (a small project). Try them yourself first, and peek at the answers when you get stuck. If you're short on time, do the one that interests you most and read the answers to the others.

## The Example Code

All the code in this book lives in the book's repository, https://github.com/jiminelee/python-with-ai, in the `companion` folder, with one folder per chapter. Chapters 1 through 9 use notebooks, and [Chapter 10](ch10-from-notebook-to-project.md) onward uses Python files. Each folder runs on its own, so you can open the book at any chapter and its code will work. The answers to the exercises are in the `companion/exercises/` folder.

## When You Get Stuck

- If installing or running something for the first time goes wrong, see [Section 1.8](ch01-running-ai-on-your-computer.md#s1-8), "When Something Goes Wrong."
- If you get an error message, look it up in [Appendix B](appendix-b-error-dictionary.md), "A Dictionary of Common Errors." The entries are named after the error on the last line of the message, such as `NameError`.
- If you forget some syntax, check [Appendix D](appendix-d-grammar-summary.md), "Python Syntax at a Glance." It also tells you which section covered it.
- If you're starting a new chapter's example folder, [Appendix F](appendix-f-chapter-setup.md) lists the setup steps in one place.
- If a word is new to you, look it up in Appendix G, the glossary. Each entry points back to the section that explains it.
- If you find a mistake in the book or get stuck on something these pages don't cover, open an issue at [github.com/jiminelee/python-with-ai/issues](https://github.com/jiminelee/python-with-ai/issues).

## What the Examples Were Tested With

Every example in this book was run and verified in late 2026, and the model names, prices, and service limits were last checked on November 27, 2026, with:

| | Version |
|---|---|
| Python | 3.13.18 (setup also checked with 3.15.2) |
| Ollama | 0.40.18 (or later) |
| `openai` library | 3.59.0 |
| Chat model | `qwen3.5:4b` (or `qwen3.5:2b` when it's too slow) |
| Embedding model | `nomic-embed-text` |

Any Python from 3.12 and any Ollama from 0.13.3 will work.

Some details in this book age faster than the code does: model names, prices, the limits of Render's free plan, and what the buttons on a website look like. When the book gives one of these, it says "at the time of writing."

Prices are all collected in [Section A.4](appendix-a-openai.md#sA-4), so that's the one place to look first. If something doesn't match what you see, the official documentation wins. [Section 21.8](ch21-from-here-to-production.md#s21-8) comes back to that habit. Starting in [Chapter 10](ch10-from-notebook-to-project.md), the exact library versions each project chapter uses are in that chapter's `requirements.txt` file (Chapters 1 through 9 pin versions in their notebook's setup cell instead).
