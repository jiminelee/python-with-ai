# Python with AI from Scratch

*Learn to Code by Building Your Own AI Web Service*, by Jimin Lee

**Read the book online: https://jiminelee.github.io/python-with-ai/**

This book teaches Python from the very first line to people who have never programmed. Every example talks to an AI model running on your own computer, so you can follow the whole book for free. By the end, you'll have built a web service that reads documents and answers questions about them, and you'll know how to put it on the internet.

## What's in this repository

| Folder | What it holds |
|---|---|
| [`companion/`](companion/) | Every code example from the book, one folder per chapter, plus the answers to the exercises. Start here if you're reading the book. |
| [`book/`](book/) | The book itself, written in Markdown and built with [Quarto](https://quarto.org/). |

## Get the code

Click the green **Code** button at the top of this page and choose **Download ZIP**, then unzip it. Or, if you use Git:

```
git clone https://github.com/jiminelee/python-with-ai.git
```

Chapter 1 of the book walks you through installing Python, VS Code, and Ollama, and opening the first example. [`companion/README.md`](companion/README.md) lists what each chapter folder holds and the versions the examples were tested with.

## Build the book yourself

You don't need to do this to read the book. If you'd like to, install Quarto, then run this from the repository folder:

```
quarto preview book
```

The book is rebuilt and published automatically whenever `main` changes (see `.github/workflows/publish.yml`).

## Found a mistake?

Please [open an issue](https://github.com/jiminelee/python-with-ai/issues). Tell us the chapter and section, what you expected, and what happened instead.

## License

The book text and the code are both released under the [MIT License](LICENSE). The Willow Creek Library and everything about it are fictional.
