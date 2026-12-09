# Companion Code

This folder holds every code example from the book *Python with AI from Scratch: Learn to Code by Building Your Own AI Web Service*. Each chapter has its own folder, and each folder runs on its own. You can open the book at any chapter and the code for that chapter will work without the earlier ones.

Read the book online at https://jiminelee.github.io/python-with-ai/.

## What you need

- **Python** 3.12 or later
- **VS Code** with the Python and Jupyter extensions
- **Ollama** 0.13.3 or later
- The models used in this book (see [Models](#models))

Chapter 1 walks you through installing all of these on Windows and macOS.

## Your computer

| | Minimum | Recommended |
|---|---|---|
| Memory (RAM) | 8 GB | 16 GB or more |
| Graphics card (GPU) | Not needed | Not needed |
| Operating system | Windows or macOS | Windows or macOS |

Every example runs on the minimum setup. It may be slow, but it will finish.

## Models

| Use | Default | If it's too slow | If you have 16 GB or more |
|---|---|---|---|
| Chat | `qwen3.5:4b` | `qwen3.5:2b` | `qwen3.5:9b` |
| Embeddings | `nomic-embed-text` | | |

## Settings

All examples read four settings:

| Name | What it is | Value for Ollama |
|---|---|---|
| `AI_BASE_URL` | Where the AI server lives | `http://localhost:11434/v1/` |
| `AI_MODEL` | The chat model | `qwen3.5:4b` |
| `AI_EMBED_MODEL` | The embedding model | `nomic-embed-text` |
| `AI_API_KEY` | Your key for a cloud API | Any text works, such as `ollama` |

In Chapters 2 to 9, these live in the first cell of each notebook. From Chapter 10 on, they live in a `.env` file. Each chapter folder has a `.env.example` you can copy.

## Folders

| Folder | What's inside |
|---|---|
| `ch01/` | A notebook (`ch01.ipynb`) that checks your setup and makes your first AI call |
| `ch02/` to `ch09/` | Jupyter notebooks (`chNN.ipynb`). Chapter 8 also has a small module, `library_tools.py` |
| `ch10/` to `ch16/` | Python files, one per section (`sNN_name.py`). `ch16/web/` is the ready-made chat page |
| `ch17/steps/`, `ch17/final/` | The final project at each step of Chapter 17, and finished |
| `ch18/` | The finished project plus its tests (`pytest`) and the phrase-check evaluation |
| `ch19/` | The finished project plus the AI judge, the model comparison, and the injection experiment |
| `ch20/final/` | The finished project, ready to deploy to the cloud |
| `appendix-a/` | Examples that run on the OpenAI API (this costs money) |
| `appendix-e/` | Tool calling examples (optional; nothing later depends on them) |
| `exercises/` | Answers to the end-of-chapter exercises |

## Tested with

Each chapter's README lists the exact versions it was tested with.

| | Version |
|---|---|
| Tested on | November 25, 2026 (Chapters 16 to 20: December 1, 2026) |
| Python | 3.13.18 |
| Ollama | 0.40.18 (Chapters 16 to 20: 0.40.19) |
| `openai` | 3.59.0 |

## License

MIT. See [LICENSE](LICENSE). The library guide and the other example data are covered by the same license.
