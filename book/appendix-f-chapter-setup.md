# Appendix F: Setting Up a Chapter Folder

Every example folder from [Chapter 11](ch11-the-internet-and-apis.md) on is a small project of its own. Each one needs the same few steps before its code will run. This appendix is the one place where those steps are written down, so you can flip here at the start of a chapter instead of hunting through [Chapter 10](ch10-from-notebook-to-project.md). [Section 10.3](ch10-from-notebook-to-project.md#s10-3) and [Section 10.4](ch10-from-notebook-to-project.md#s10-4) explain why each step exists.

## F.1 The Six Steps {#sF-1}

Do these once for each chapter folder (`companion/ch11`, `companion/ch12`, and so on).

1. In VS Code, open the chapter's folder with **File** > **Open Folder**.
2. Open a terminal with **View** > **Terminal**. It starts in the folder you opened.
3. Make a virtual environment and activate it.
4. Install the libraries with `pip install -r requirements.txt`.
5. Copy `.env.example` to `.env`.
6. Choose the `.venv` Python with **Python: Select Interpreter**.

Here are steps 3 to 5 as commands. In Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

On macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

For step 6, open the Command Palette (Ctrl+Shift+P on Windows, Cmd+Shift+P on macOS), choose **Python: Select Interpreter**, and pick the item with `.venv` in it.

## F.2 The Next Day {#sF-2}

When you come back to a folder you've already set up, you only need to activate the virtual environment again (step 3, the second command). VS Code may do it for you. Check that `(.venv)` shows up at the start of the terminal prompt. If the example calls the AI, Ollama has to be running too.

## F.3 Chapters That Differ {#sF-3}

A few folders need one extra thing.

| Folder | What's different |
|---|---|
| `companion/ch15` | Ollama needs both a chat model and an embedding model. [Chapter 15](ch15-embeddings-and-rag.md) shows how to download the second one. |
| `companion/ch17` | Make one `.venv` in the top `ch17` folder and run `pip install -r final/requirements.txt`. Copy `.env.example` to `.env` inside the step folder you run. |
| `companion/ch18` | `requirements.txt` adds `pytest`. |
| `companion/ch20/final` | With the `.env.example` as it is, it runs with Ollama, like [Chapter 17](ch17-final-project.md). [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2) shows how to switch to OpenAI. |

## F.4 When Something Goes Wrong {#sF-4}

| What you see | Where to look |
|---|---|
| `ModuleNotFoundError` | You haven't activated `.venv`, or skipped step 4. Check for `(.venv)` in the prompt, then see [Appendix B](appendix-b-error-dictionary.md). |
| `KeyError: 'AI_BASE_URL'` | You skipped step 5. See [Appendix B](appendix-b-error-dictionary.md). |
| PowerShell says running scripts is disabled | See [Appendix B](appendix-b-error-dictionary.md), "When You Can't Activate the Virtual Environment (Windows PowerShell)". |
| The **Run Python File** button can't find a library | You skipped step 6. |
| A connection error when you call the AI | Ollama isn't running. [Section 1.8](ch01-running-ai-on-your-computer.md#s1-8) shows how to start it. |
