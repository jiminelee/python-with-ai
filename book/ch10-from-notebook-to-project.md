# Chapter 10: From Notebook to Project

Say you want to show a friend the `Chatbot` you built in [Chapter 9](ch09-classes.md). If you send them the notebook file, your friend has to open VS Code, pick a kernel, and run the cells in order from the top. They also have to edit the settings cell to fit their computer. And if you'd put a secret key for a cloud AI service in that settings cell, you'd be sending them the key along with everything else.

Real programs don't travel like that. They start with a single command, they come with a list of the libraries they need, and they keep secret settings separate from the code.

Time to leave notebooks behind and build a project made of `.py` files. You'll run a program from the terminal, install libraries separately for each project, and move your settings into a `.env` file. None of it is flashy, but these habits are exactly what you'll rely on in Part 4, when you put your web service on the internet.

Here's what you'll learn:

- When to use a notebook and when to use a `.py` file
- The basic terminal commands
- What virtual environments, `pip`, and `requirements.txt` are
- How to manage settings with `.env` and `python-dotenv`
- How to move notebook code into `.py` files

This chapter introduces more tools than any other, so go slowly. Nothing here is hard on its own, and each tool comes back in every later chapter. Sections 10.2 through 10.5 are the core.

It works well in two sittings. The first covers the terminal, virtual environments, and `pip` (Sections 10.1 to 10.3), and you can stop at the checkpoint at the end of 10.3. The second covers `.env` settings and moving notebook code into files (Sections 10.4 and 10.5). If a step in the first half doesn't work, you're not alone, because this is where most people get stuck. [Appendix B](appendix-b-error-dictionary.md) lists the usual causes.

The examples for this chapter are in the `companion/ch10/` folder. This time, it isn't a notebook. It's a small project made of several files.

From this chapter on, the file name above a code block shows which file in the companion folder the code comes from. A block labeled `s02_hello.py` is the file `companion/ch10/s02_hello.py`. When a file appears in several pieces, every piece carries the same label. Read them from top to bottom, and you have the whole file.

## 10.1 Notebooks and .py Files {#s10-1}

The notebooks you've used so far are a great tool for learning. You could run a little code at a time and see the result right below it. But notebooks have weak spots too:

- The results depend on the order you run the cells in. The "run the settings cell first" advice from [Chapter 1](ch01-running-ai-on-your-computer.md) is one example.
- You need VS Code and a kernel to start the program.
- It's awkward for other programs to use a notebook's code. [Chapter 8](ch08-errors-and-modules.md) built its module as a `.py` file, not a notebook, for this reason.

`.py` files are the opposite. They always run in the same order, top to bottom, they start with one command in the terminal, and other files can `import` them. Programs that need to keep running, like web services, are always built from `.py` files.

To sum up: use notebooks to experiment and learn, and use `.py` files for programs you've finished and want to run and share. Professional developers use both.

From this chapter on, this book uses `.py` files.

## 10.2 Terminal Basics {#s10-2}

In [Chapter 1](ch01-running-ai-on-your-computer.md), you used the terminal to run Python and Ollama. Now let's get a little more comfortable with it. From this chapter on, the terminal inside VS Code is the handiest one to use.

Open the `companion/ch10` folder in VS Code (**File** > **Open Folder**), and open a terminal with **View** > **Terminal**. On Windows, check the terminal dropdown on the right to make sure it says **PowerShell** (not Command Prompt or Git Bash). The terminal starts in the folder you opened.

A terminal is always "inside" some folder. That folder is called the **working directory**. Here are the commands you'll use most:

| What it does | Windows (PowerShell) | macOS |
|---|---|---|
| Show the working directory | `pwd` | `pwd` |
| List the files in the folder | `dir` | `ls` |
| List hidden files too | `dir -Force` | `ls -a` |
| Go to another folder | `cd folder-name` | `cd folder-name` |
| Go up one level | `cd ..` | `cd ..` |
| Copy a file | `copy old.txt new.txt` | `cp old.txt new.txt` |

On Linux, use the macOS commands. Type the first few letters of a file or folder name and press the Tab key, and the terminal fills in the rest for you. It's a great way to cut down on typos.

### Running a .py File

Let's run `s02_hello.py`. From this chapter on, the name of each file you run starts with a number that follows the chapter's sections. That way, the files line up in the order you'll use them. `s02_hello.py` goes with [Section 10.2](ch10-from-notebook-to-project.md#s10-2). Files without a number, like `chatbot.py` later in this chapter, are modules that other files import.

```{.python filename="s02_hello.py"}
print("Hello from a .py file!")
print("Willow Creek Library opens at 9:00 on weekdays and Saturdays.")
```

Type this in the terminal. On macOS and Linux, use `python3` instead of `python`. (Once you activate a virtual environment, `python` works there too. [Section 10.3](ch10-from-notebook-to-project.md#s10-3) covers that.)

```
python s02_hello.py
```

```
Hello from a .py file!
Willow Creek Library opens at 9:00 on weekdays and Saturdays.
```

This is what you did with VS Code's **Run Python File** button in [Chapter 8](ch08-errors-and-modules.md), done with a terminal command instead. In fact, that button types this same command into the terminal for you. If the file name is wrong, or the file is in a different folder, you'll get a `No such file or directory` error. When that happens, check the working directory and its files with `pwd` and `dir` (or `ls`).

## 10.3 Virtual Environments, pip, and requirements.txt {#s10-3}

In [Chapter 1](ch01-running-ai-on-your-computer.md), you installed a library with `%pip install openai`. That library went into the one Python installed on your computer, for everything to share. But once you have several projects, that causes trouble. The projects in this book were built with `openai` 3.59.0, but a project you start a year from now might need a newer version. One Python can't have two versions of the same library installed at once.

So each project gets its own private shelf of libraries. This is called a **virtual environment**. A virtual environment is a folder inside your project folder, with its own copy of Python and its own libraries installed in it.

### Creating and Activating a Virtual Environment

In a terminal in the `companion/ch10` folder, type this (`python3` on macOS and Linux):

```bash
python -m venv .venv
```

A folder called `.venv` appears. The dot at the start of the name means "a folder that's normally kept hidden," and `.venv` is a common name for a virtual environment folder. (On Ubuntu or Debian Linux, if this fails with a message about `ensurepip`, install `python3-venv` with your package manager first.)

To use the virtual environment you made, you **activate** it. In Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS and Linux:

```bash
source .venv/bin/activate
```

Once it's active, `(.venv)` shows up at the start of the terminal prompt. From then on, the `python` and `pip` you run in that terminal are the ones inside the virtual environment.

> **If Windows blocks Activate.ps1,** you may see an error like "running scripts is disabled on this system." PowerShell blocks scripts from running as a safety measure. As the Python documentation suggests, run this command once, then try activating again.
>
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

To leave the virtual environment, type `deactivate`. When you open a new terminal, you have to activate it again. VS Code sometimes finds the `.venv` in your project folder and activates it for you.

Tell VS Code to use this virtual environment's Python, too. Open the Command Palette (Ctrl+Shift+P on Windows, Cmd+Shift+P on macOS). Choose **Python: Select Interpreter**, and pick the item in the list that has `.venv` in it. That way, the **Run Python File** button finds the libraries you installed in the virtual environment as well. If you skip this, you can end up with code that runs fine in the terminal but fails with `ModuleNotFoundError` when you click the button.

### pip and requirements.txt

**pip** is the program that installs Python libraries. The `%pip install` in [Chapter 1](ch01-running-ai-on-your-computer.md) was pip being called from inside a notebook. In the terminal, you write `pip install library-name`.

The libraries this project needs are listed in a `requirements.txt` file:

```
openai==3.59.0
python-dotenv==1.2.4
```

The number after `==` is the version. This book was tested with these versions, so they're pinned exactly. Check that `(.venv)` appears at the start of your prompt before installing—otherwise packages won't go into your virtual environment (and macOS or Linux may show an `externally-managed-environment` error). With this file, you can install everything with one command:

```
pip install -r requirements.txt
```

`-r` means "install what's listed in this file." To see what's installed, use `pip list`:

```
Package           Version
----------------- -------
openai            3.59.0
python-dotenv     1.2.4
```

(In reality, the list is longer, because the other libraries these two need get installed along with them.)

Now, when you share the project with a friend, you don't need to send the `.venv` folder. It's big, and its contents are different on each operating system. Send `requirements.txt` instead. Your friend can make a virtual environment on their own computer and install the same versions.

> **Checkpoint.** This is a good place to stop for the day. You should be able to open a terminal in a project folder, run a `.py` file with `python`, activate a `.venv` so that `(.venv)` appears at the start of the prompt, and install a library with `pip`. If you can, the rest of the chapter will go smoothly. If not, reread the part of Sections 10.2 and 10.3 that lost you, and check [Appendix B](appendix-b-error-dictionary.md).

## 10.4 Managing Settings with .env {#s10-4}

Since [Chapter 1](ch01-running-ai-on-your-computer.md), you've been writing `AI_BASE_URL`, `AI_MODEL`, and `AI_API_KEY` in the settings cell. Right now you're using Ollama, so any value works for the key. But when you switch to OpenAI in [Chapter 20](ch20-deploying-to-the-cloud.md), a real secret key goes in there. If the secret key is in your code, it goes wherever the code goes, whether you send it to a friend or put it on the internet. And if someone else uses your key, you're the one who pays.

So settings live in a separate file, outside the code. That file is `.env`. The project comes with an example file, `.env.example`:

```
# Copy this file to .env, then change the values if you need to.
# .env is listed in .gitignore, so it never gets committed.
AI_BASE_URL=http://localhost:11434/v1/
AI_MODEL=qwen3.5:4b
AI_API_KEY=ollama
```

You write one `name=value` per line, and lines starting with `#` are comments. Copy this file to make `.env`. On Windows:

```powershell
copy .env.example .env
```

On macOS and Linux:

```bash
cp .env.example .env
```

A setting like this, given to a program from outside it, is called an **environment variable**. The `python-dotenv` library reads a `.env` file and turns its lines into environment variables. (Notice that the package you installed is named `python-dotenv`, while the module you import is `dotenv`—in Python, install names and import names don't always match.) Here's `s04_settings.py`, which uses it:

```{.python filename="s04_settings.py"}
import os

from dotenv import load_dotenv

load_dotenv()

AI_BASE_URL = os.environ["AI_BASE_URL"]
AI_MODEL = os.environ["AI_MODEL"]
AI_API_KEY = os.environ["AI_API_KEY"]

if __name__ == "__main__":
    print("AI_BASE_URL:", AI_BASE_URL)
    print("AI_MODEL:", AI_MODEL)
    if AI_API_KEY:
        print("AI_API_KEY:", AI_API_KEY[:2] + "...")
    else:
        print("AI_API_KEY: (empty)")
```

- `import os` brings in a standard library module with features related to the operating system. `os.environ` is a dictionary-like object that holds the environment variables.
- `load_dotenv()` reads the `.env` file in the same folder (or a folder above it) and puts its values into `os.environ`.
- `os.environ["AI_MODEL"]` gets a value out, the same way as with a dictionary in [Chapter 5](ch05-dictionaries-and-data-structures.md).

The code doesn't print the whole key, only its first two characters. Not printing secret keys on the screen is a good habit too.

```
python s04_settings.py
```

If you forget to create `.env` first, it ends like this:

```
KeyError: 'AI_BASE_URL'
```

That's the `KeyError` you saw in [Chapter 5](ch05-dictionaries-and-data-structures.md). Without a `.env` file, there's no environment variable with that name. With `.env` in place, the settings get read:

```
AI_BASE_URL: http://localhost:11434/v1/
AI_MODEL: qwen3.5:4b
AI_API_KEY: ol...
```

```mermaid
flowchart TD
    env[".env<br/>AI_BASE_URL=...<br/>AI_MODEL=...<br/>AI_API_KEY=..."] -- "load_dotenv()" --> os["os.environ"]
    os -- "os.environ['AI_MODEL']" --> code["s05_chat.py"]
    gi[".gitignore<br/>.env"] -. "keeps .env out of Git" .-> env
```
*Figure 10-1: The settings live in `.env`. `load_dotenv()` reads them into `os.environ`, and the code gets them by name (you'll build `s05_chat.py` in [Section 10.5](ch10-from-notebook-to-project.md#s10-5)). `.gitignore` keeps `.env` out of Git.*

With this setup, changing the model means changing one line in `.env`, not your code. The "if it's too slow, switch to 2b" advice from [Chapter 1](ch01-running-ai-on-your-computer.md) now means changing `.env` to `AI_MODEL=qwen3.5:2b`. And when you move to OpenAI in [Chapter 20](ch20-deploying-to-the-cloud.md), you'll leave the code almost untouched and change only the values in `.env`.

> **If an environment variable already exists,** `load_dotenv()` won't overwrite it. So if you've edited `.env` and the change doesn't show up, check whether an environment variable with the same name has been set somewhere else. Cloud servers take advantage of this: there's no `.env` file, and you enter the environment variables on the server's settings page instead ([Chapter 20](ch20-deploying-to-the-cloud.md)).

## 10.5 Moving Notebook Code into .py Files {#s10-5}

Now let's move the `Chatbot` from [Chapter 9](ch09-classes.md) into a project. We'll split the notebook's cells into two files, based on what each part does.

First, `chatbot.py` holds only the `Chatbot` class. It's a module for other files to use.

```{.python filename="chatbot.py"}
"""A chatbot with a personality and a memory (from Chapter 9)."""

from openai import OpenAI


class Chatbot:
    def __init__(self, client: OpenAI, model: str, personality: str):
        self.client = client
        self.model = model
        self.personality = personality
        self.messages = []

    def ask(self, question: str) -> str:
        self.messages.append({"role": "user", "content": question})
        response = self.client.responses.create(
            model=self.model,
            input=self.messages,
            instructions=self.personality,
            reasoning={"effort": "none"},
        )
        answer = response.output_text
        self.messages.append({"role": "assistant", "content": answer})
        return answer

    def reset(self) -> None:
        self.messages = []
```

One thing is different from [Chapter 9](ch09-classes.md). The client and the model name aren't read from global variables anymore; they come in as parameters to `__init__`. (Notice `client: OpenAI`—class names work as type hints the same way `str` and `int` do.)

In the notebook, there was always a `client` in a cell above. A module can't count on that, because it doesn't know where it'll be imported.

It's safer to have the things it needs handed in from outside. It's the same idea as in [Section 6.4](ch06-functions.md#s6-4): take the values a function needs as parameters.

Second, `s05_chat.py` is the program you actually run.

```{.python filename="s05_chat.py"}
"""Chat with the Willow Creek Library helper in the terminal."""

import os

from dotenv import load_dotenv
from openai import OpenAI

from chatbot import Chatbot

PERSONALITY = (
    "You are the help desk at Willow Creek Library. "
    "Use plain text. Answer in one to three short sentences."
)


def main() -> None:
    load_dotenv()
    client = OpenAI(
        base_url=os.environ["AI_BASE_URL"], api_key=os.environ["AI_API_KEY"]
    )
    bot = Chatbot(client, os.environ["AI_MODEL"], PERSONALITY)

    print("Ask me anything. Type 'quit' to stop.")
    while True:
        question = input("You: ").strip()
        if question.lower() == "quit":
            break
        if question:
            print("Helper:", bot.ask(question))
    print("Bye!")


if __name__ == "__main__":
    main()
```

Compare it with the notebook code, and you'll see the typical shape of a `.py` file:

- At the top is a docstring that says what the file is.
- Next come the `import`s, gathered together. By convention, they go in this order: the standard library (`os`), libraries you installed (`dotenv`, `openai`), and then your own modules (`chatbot`).
- Values that don't change go near the top, with capitalized names (`PERSONALITY`).
- The work goes in a `main()` function, which is called from `if __name__ == "__main__":` at the bottom. As you learned in [Section 8.4](ch08-errors-and-modules.md#s8-4), that means the chat starts only when you run this file directly.

Let's run it in a terminal where the virtual environment is active:

```
python s05_chat.py
```

```
Ask me anything. Type 'quit' to stop.
You: What is a library card for?
Helper: A library card grants you access to all books, magazines, and digital resources on our shelves. It also allows you to check out materials for free and borrow them up to the limit set in your account.
You: Do I need one to read there?
Helper: No, you do not need a library card to simply enter or read books at our tables. You only need one if you want to check out physical items or access online databases.
You: quit
Bye!
```

No notebook needed. The chatbot ran from one command. Give this whole folder to a friend (minus `.venv` and `.env`), and they can make a virtual environment and a `.env` by following this chapter, then run the same chatbot.

> **Setting Up Each Chapter from Now On**
>
> From [Chapter 11](ch11-the-internet-and-apis.md) on, each chapter's example folder (`companion/ch11`, `companion/ch12`, ...) is a project of its own, with its own `.venv` so each chapter runs on its own without version conflicts. Follow these steps every time you start a new chapter:
>
> 1. In VS Code, open the chapter's folder with **File** > **Open Folder**.
> 2. Open a terminal with **View** > **Terminal**.
> 3. Make a virtual environment (`python -m venv .venv`, or `python3` on macOS and Linux) and activate it.
> 4. Install the libraries with `pip install -r requirements.txt`.
> 5. Copy `.env.example` to `.env`.
> 6. Choose the `.venv` Python with **Python: Select Interpreter**.
>
> [Appendix F](appendix-f-chapter-setup.md) repeats these steps in one place, so you can flip to it at the start of any chapter.
>
> When you come back to the same chapter the next day, you only need to redo the activation in step 3 (and VS Code may do it for you). Check that `(.venv)` shows up at the start of the prompt. If the example calls the AI, Ollama needs to be running too.

> **Checkpoint.** You met a lot of tools in a short time, so here's what you should be able to do now. Open a terminal in a project folder, activate its `.venv`, and see `(.venv)` at the start of the prompt. Install its libraries with `pip install -r requirements.txt`. Run `python s05_chat.py` and get an answer. If you can do those three things, you're ready for [Chapter 11](ch11-the-internet-and-apis.md), and the habits will feel natural by the end of the next chapter. If one of them fails, check [Appendix B](appendix-b-error-dictionary.md).

A last note about Git. You'll meet it properly in [Chapter 20](ch20-deploying-to-the-cloud.md), when you put the finished service online. For now, one habit is worth starting: this chapter's folder comes with a `.gitignore` file, a list of files Git should never upload. It looks like this:

```
# Your settings and keys. Never commit these.
.env

# Python
__pycache__/
*.pyc
.venv/
```

`.env`, which holds your secret settings, and `.venv`, which you can always rebuild, stay out of any history. Once a key has been uploaded to GitHub, someone may have copied it already, even if you delete it. So whenever you start a project, copy `.gitignore` along with the other files.

## Summary

- Use notebooks for experimenting and learning, and `.py` files for programs you've finished and want to run and share.
- A terminal is always inside a working directory. Move with `cd`, list files with `dir` (Windows) or `ls` (macOS and Linux), and run a program with `python file.py`.
- A virtual environment (`python -m venv .venv`) keeps each project's libraries separate. Pin versions in `requirements.txt`, and you can rebuild the same setup with one command, `pip install -r requirements.txt`.
- Keep settings and secret keys in `.env`, and read them with `load_dotenv()` and `os.environ`. To change the model, you edit `.env`, not your code.
- Write a `.py` program in this order: docstring, `import`s, constants, functions, and `if __name__ == "__main__":`. Pass the values a module needs as parameters.
- Put `.env` and `.venv` in `.gitignore` so secrets and clutter never get uploaded. [Chapter 20](ch20-deploying-to-the-cloud.md) teaches Git itself.

## Exercises

1. **Say which settings are missing.** ★★☆ Without `.env`, `s04_settings.py` ended with a `KeyError`. Write a program that instead names every one of the three required settings that's missing and tells the user to copy `.env.example`. Write a function that returns a list of the missing names, and print the result from `if __name__ == "__main__":`. (Hint: like `get()` in [Chapter 5](ch05-dictionaries-and-data-structures.md), `os.environ.get()` returns `None` when the name isn't there.) To test it, temporarily rename `.env` and run the script.

2. **Count the words in a file you name.** ★★☆ Write a program that prints the number of words in a file when you run it as `python count_words.py file-name` in the terminal. The values you type after the command go into a list called `sys.argv`, from the standard library module `sys`. `sys.argv[0]` is the program's name, and the values you typed start at `sys.argv[1]`. Be sure to pass a filename on the command line (or check `len(sys.argv)` first), so `sys.argv[1]` doesn't raise an `IndexError`. (Hint: `text.split()` with no arguments splits on spaces and newlines, giving you a list of words.) Try it on `../ch07/data/borrowing.txt` from [Chapter 7](ch07-strings-and-files.md) (or copy that file into your current folder first).

3. **Check what Git would ignore.** ★☆☆ Copy the chatbot project from [Section 10.5](ch10-from-notebook-to-project.md#s10-5) into a folder of your own and change its personality (`PERSONALITY`). Make sure `.gitignore` was copied too (hidden files can be skipped if you copy files one by one). Open it and name the two kinds of file it keeps out of Git, and say why `.env` is one of them.
