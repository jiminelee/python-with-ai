# Chapter 1: Running AI on Your Own Computer

You type a question. A few seconds later, an answer appears, written by an AI. Nothing left your computer while that happened. You didn't sign up for anything, paste in a key, or type a credit card number. The AI lives on your laptop, the same way a music player or a photo editor does.

You'll do exactly that before this chapter is over. There's some installing to get through first, and that's what most of the chapter is about. You only have to do it once. Every example in the rest of the book runs on the setup you build here.

Plan on 30 to 60 minutes, most of it waiting for downloads. It's fine to split the chapter over two sittings. A good stopping point is the end of [Section 1.4](ch01-running-ai-on-your-computer.md#s1-4), once you've chatted with the AI.

Here's the route. Check your computer ([Section 1.2](ch01-running-ai-on-your-computer.md#s1-2)), then install Ollama and a model (1.3) and talk to the AI in the terminal (1.4). After that, install Python and VS Code (1.5) and make your first call from Python (1.6).

Here's what you'll learn:

- How to check whether your computer is ready to run an AI model
- How to install Python, VS Code, and Ollama on Windows or macOS
- How to talk to an AI in the terminal, and then from your first lines of Python

## 1.1 What You'll Build in This Book {#s1-1}

Before we install anything, let's look at where we're headed.

By the end of the book, you'll have a web service called Library Q&A. It answers questions about a library, and it bases its answers on the library's guide for visitors. The library is the Willow Creek Library, a made-up neighborhood library that we'll use for examples all through the book.

Here's what it's like to use. You open the service in your browser and type a question:

> Can I renew a book more than once?

The answer shows up a few words at a time, as if someone were typing it:

> Yes, you can renew most items twice online unless someone else has placed a hold on them. However, library cards themselves must be renewed every three years.
>
> Sources: Borrowing and Renewals, Library Cards

![Figure 1-1: The finished Library Q&A service in a browser, showing a question, a streamed answer, and its sources.](assets/ch01/fig1-1-library-qa.png)\
*Figure 1-1: The finished Library Q&A service in a browser, showing a question, a streamed answer, and its sources.*

Look at that last line. The service doesn't stop at an answer. It tells you which parts of the guide the answer came from, so you can check for yourself. That's an important habit when you work with AI, because AI gets things wrong. You'll catch it doing that later in this very chapter.

You'll build Library Q&A one piece at a time:

- In this chapter, you'll get your computer ready.
- In Part 1 (Chapters 2–9), you'll learn Python itself. Each topic comes with a small AI example, so you'll be talking to an AI from your first week.
- In Part 2 (Chapters 10–11), you'll see how real projects are organized and how programs talk to each other over the internet.
- In Part 3 (Chapters 12–15), you'll go deeper with AI. You'll keep a conversation going, get answers back as data, and search your own documents.
- In Part 4 (Chapters 16–20), you'll turn all of it into a web service, check that it works and answers well, and put it on the internet.
- Finally, [Chapter 21](ch21-from-here-to-production.md) looks at what else you'd need to learn to run a service that lots of people use.

You don't need any programming experience. If you've never written a line of code, this book was written for you.

## 1.2 Check Your Computer {#s1-2}

AI models are big. The one we'll use takes up about 3.3 GB on disk and close to 4 GB of memory while it runs. So before you install anything, let's make sure your computer has room for it.

You need three things:

| | Minimum | Recommended |
|---|---|---|
| Memory (RAM) | 8 GB | 16 GB or more |
| Free disk space | 15 GB | 25 GB or more |
| Operating system | Windows 11 (or Windows 10 version 22H2), or macOS 14 (Sonoma) or later | The latest version |

Linux users can follow along too using their distribution's package manager and Ollama's Linux install script; the steps below focus on Windows and macOS.

You don't need a graphics card. Every example in this book runs on your computer's main processor, the central processing unit (CPU). A graphics card or an Apple silicon Mac will make things faster, but neither is required.

### On Windows

1. Open the **Start** menu and click **Settings**.
2. Click **System**, then **About**.
3. Under *Device specifications*, find **Installed RAM**. Under *Windows specifications*, find **Edition** and **Version**.

To see your disk space, open **File Explorer** and click **This PC**. The bar under your main drive (usually **C:**) shows how much space is left.

### On macOS

1. Click the Apple menu in the top-left corner of the screen.
2. Click **About This Mac**.
3. The window shows your chip, your memory, and your macOS version.

To see your disk space, go to the Apple menu, then **System Settings**, then **General**, then **Storage**.

### What the Numbers Mean for You

With 16 GB or more, you've got plenty of room. You can leave your browser and other apps open while the AI runs.

With 8 GB, everything in this book still works, but it's tight. The operating system, VS Code, and a web browser can use up more than half of your memory on their own, and the AI needs most of what's left.

So close your browser and any apps you aren't using right before you run the AI. Running short on memory won't freeze your computer for good. It will slow way down while it shuffles data out to the disk.

If you have less than 8 GB, or your operating system is older than the versions in the table, the examples may not run. [Section A.7](appendix-a-openai.md#sA-7) in [Appendix A](appendix-a-openai.md) shows you how to follow the book with a cloud AI service instead. That works on almost any computer, but it costs money.

## 1.3 Install Ollama and Download a Model {#s1-3}

An AI model is a big file full of numbers, learned from an enormous amount of text. On its own, it can't do anything. You need a program that loads the model, feeds it your question, and turns the numbers that come out back into words.

That program is **Ollama**. It's free, and it runs on Windows, macOS, and Linux. Once it's installed, it waits quietly in the background until some program asks it a question.

### Install Ollama

1. Go to [ollama.com/download](https://ollama.com/download). Make sure the tab for your operating system (**Windows** or **macOS**) is selected. You could install it with the one-line command in the box at the top, but in this book we'll use the installer. Click **Download manually** under that box to download it. On Windows the file is `OllamaSetup.exe`, and on macOS it's `Ollama.dmg`.
2. On Windows, open the file and follow the installer. You don't need administrator rights. When it finishes, Ollama starts in the background, and you'll see its icon near the clock.
3. On macOS, open the file and drag **Ollama** into your **Applications** folder. Then open it from Applications. The first time, it may ask whether it can install its command-line tool. Say yes.

![Figure 1-2: The Ollama download page.](assets/ch01/fig1-2-ollama-download.png)\
*Figure 1-2: The Ollama download page.*

When you first open Ollama, you may see a welcome screen that suggests signing in or connecting to the cloud. You don't need either for this book. Everything we do runs on your own computer. If you already had Ollama installed from an earlier project, update it to the latest version (this book requires Ollama 0.13.3 or later).

### Choose the Model

Ollama doesn't come with any models. You download the ones you want. This book uses a model called `qwen3.5:4b`. Here's what the name means:

- `qwen3.5` is the model family. It's made by a company called Alibaba, and anyone can use it for free.
- `4b` means the model has about 4 billion **parameters**. Parameters are the numbers the model learned during training. As AI models go, that's on the small side, which is why it fits on a laptop.

### Open a Terminal

To download a model, you'll type a command. Commands go into a **terminal**, a window where you control your computer by typing instead of clicking.

- On Windows, press the Windows key, type `Terminal`, and press Enter. If you're on Windows 10 and no app called Terminal shows up, type `PowerShell` instead.
- On macOS, press Command+Space, type `Terminal`, and press Enter.

Type the command, press Enter, and the computer shows you the result. Programmers use the terminal every day, because typing a command is often faster than hunting for a button.

### Pull the Model

In the terminal, type:

```bash
ollama pull qwen3.5:4b
```

The download is about 3.3 GB. Depending on your internet connection, it takes anywhere from a few minutes to half an hour. You'll see a progress bar while it downloads, and `success` when it's done.

To see the models you've downloaded, run:

```bash
ollama list
```

You should see `qwen3.5:4b` in the table, along with its size.

> **Using the model is free.** `qwen3.5:4b` is released under the Apache 2.0 license, so you can use it for personal projects and for work.

> **Where Does My Data Go?**
>
> Nowhere. When you run a model on your own computer with Ollama, your questions and the AI's answers all stay on your computer. The Ollama documentation says so plainly: "We don't see your prompts or data when you run locally."
>
> The model itself is a set of files in a folder called `.ollama` inside your home folder. On Windows that's `C:\Users\YourName\.ollama\models`, and on macOS it's `~/.ollama/models` (`~` stands for your home folder). If you ever need the disk space back, you can delete a model you no longer need using an Ollama command (you'll spot which one in Exercise 3).
>
> Cloud AI services are a different story. Your questions travel over the internet to another company's computers. This book does that exactly once, in [Chapter 20](ch20-deploying-to-the-cloud.md), and [Appendix A](appendix-a-openai.md) covers what to watch out for.

## 1.4 Talk to the AI in the Terminal {#s1-4}

Before we set up anything else, let's make sure the AI works. The quickest way to find out is to chat with it in the terminal.

You already used the terminal in [Section 1.3](ch01-running-ai-on-your-computer.md#s1-3) to download the model. Open one again and type:

```bash
ollama run qwen3.5:4b --think=false
```

After a moment, you'll see a prompt:

```text
>>> Send a message (/? for help)
```

Type a question and press Enter (don't type `>>>`—Ollama prints that for you):

```text
>>> What is a library card? Answer in two sentences.
```

The answer appears a word at a time. The very first answer takes longer while Ollama loads the model into memory. On an 8 GB laptop without a graphics card, expect 30 to 60 seconds before the first word appears. On the computer this book was tested on, it took about 8 seconds:

```
A library card is an identification card issued by a public or private
library that serves as proof of membership for borrowers. It typically
grants the holder the right to check out borrowed materials, register
their personal information, and access digital resources such as eBooks
and streaming services.
```

Your answer will be different. AI models usually word things a little differently each time, even for the same question. (In [Chapter 12](ch12-openai-compatible-api-basics.md), you'll learn a setting that makes the answers nearly the same every time.)

Ask a few more questions. Try asking it to explain something you know well, and see whether it gets it right.

When you're done, type `/bye` and press Enter to leave.

![Figure 1-3: A conversation with `qwen3.5:4b` in the terminal.](assets/ch01/fig1-3-terminal-chat.png)\
*Figure 1-3: A conversation with `qwen3.5:4b` in the terminal.*

### What `--think=false` Does

You might be wondering about `--think=false`. Let's leave it off and see what happens:

```bash
ollama run qwen3.5:4b
```

Ask the same question. This time the model prints `Thinking...` and writes out a long plan before it answers:

```
Thinking...
Thinking Process:
1.  **Analyze the Request:**
    *   Topic: Library card.
    *   Constraint: Answer in exactly two sentences.
2.  **Identify Key Information about a Library Card:**
...
```

It drafts several answers, compares them, and polishes one. On the test computer, the same two-sentence answer that took 8 seconds before took 2 minutes and 19 seconds.

This is called **thinking mode**. A lot of newer models "think out loud" before they answer. That helps with hard problems like math or puzzles. For the kinds of questions in this book, though, it mostly makes you wait longer.

So we turn thinking mode off everywhere in this book. In the terminal, you do that with `--think=false`. In Python code, it takes one extra line, which you'll see in the next section.

Type `/bye` to leave.

That's your first conversation with an AI, and you didn't write any code. To make the AI part of your own program, though, you need a programming language and an editor. That's next.

## 1.5 Install Python and VS Code {#s1-5}

You'll install two programs in this section:

- **Python** is a programming language. More precisely, it's the program that reads the code you write and carries it out.
- **VS Code** (Visual Studio Code) is a **code editor**, the app where you'll write and run your code. It's free, and it works the same way on Windows and macOS.

The steps are different on each operating system, so follow the part that matches yours.

### Install Python on Windows

On Windows, the official way to install Python is with a small app called the **Python install manager**. You install the manager once, and from then on it installs and updates Python for you.

1. Open your browser and go to [python.org/downloads](https://www.python.org/downloads/).
2. Click the **Download Python** button near the top of the page. This downloads the Python install manager.
3. Open the file you downloaded and click **Install**.
4. When it's done, open a terminal, as you did in [Section 1.3](ch01-running-ai-on-your-computer.md#s1-3).
5. Type `python` and press Enter.

The first time you run `python`, the install manager downloads and installs the latest Python. It may ask whether to add a folder to your PATH. PATH is the list of places where Windows looks for programs. Say yes so `python` works from any terminal window.

When it's finished, you'll see something like this:

```text
Python 3.15.2 (...)
Type "help", "copyright", "credits" or "license" for more information.
>>>
```

The `>>>` means Python is waiting for you to type some code. You won't need it yet, so type `exit()` and press Enter to leave.

> **If `python` doesn't run:** Close the terminal and open a new one. A terminal only notices new programs when it starts. If you installed Python with the traditional `.exe` installer instead of the Python install manager, run it again and check **Add python.exe to PATH** at the bottom of the first screen. If typing `python` opens the Microsoft Store instead, search Windows Settings for "App execution aliases" and turn off the `python.exe` alias. If that still doesn't help, see "Troubleshooting" in the Python documentation for Windows ([docs.python.org/3/using/windows.html](https://docs.python.org/3/using/windows.html)).

You can also get the Python install manager from the Microsoft Store. It's the same app, so use whichever you like.

### Install Python on macOS

Your Mac may already have a `python3` command, but that one isn't meant for your own projects. Install a fresh copy from python.org instead.

1. Go to [python.org/downloads](https://www.python.org/downloads/) and click **Download Python**. This downloads an installer whose name ends in `.pkg`.
2. Open the file. The macOS installer starts.
3. Click **Continue** through the Read Me and license screens, then click **Agree**.
4. Click **Install**. Enter your Mac's password if it asks for it.
5. When it's done, a Finder window called **Python 3.15** (or whichever version you installed) opens. Double-click **Install Certificates.command** in that window. A Terminal window opens and runs something for a few seconds. When it says it's finished, close the window.

Let's make sure it worked. On macOS, the command is `python3` rather than `python`. Open the **Terminal** app, as you did in [Section 1.3](ch01-running-ai-on-your-computer.md#s1-3). Then type this and press Enter:

```bash
python3 --version
```

If you see Python 3.12 or a newer version (for example, `Python 3.13.x` or `Python 3.15.2`), you're all set.

> **Which Python version do I need?** This book needs Python 3.12 or later. The examples were tested with Python 3.13 and 3.15. If there's a newer version out by the time you read this, install that one.

### Install VS Code

VS Code installs almost the same way on both systems.

1. Go to [code.visualstudio.com](https://code.visualstudio.com/) and click the download button for your system.
2. On Windows, open the file you downloaded and follow the installer. The default choices are fine.
3. On macOS, double-click the `.zip` file you downloaded to unzip it, then drag **Visual Studio Code** into your **Applications** folder in Finder.
4. Open VS Code.

### Add the Python and Jupyter Extensions

An **extension** is an add-on that teaches VS Code something new. You need two of them:

- **Python** helps VS Code understand Python code.
- **Jupyter** lets VS Code open notebooks. (You'll meet notebooks in [Section 1.6](ch01-running-ai-on-your-computer.md#s1-6).)

Here's how to install them:

1. In the bar on the left side of VS Code, click the **Extensions** icon. It looks like four small squares.
2. Type `Python` in the search box. Click the **Python** extension made by Microsoft, then click **Install**.
3. Search for `Jupyter`. Click **Jupyter** by Microsoft, then click **Install**.

![Figure 1-4: The Extensions view in VS Code with the Python extension selected.](assets/ch01/fig1-4-extensions.png)\
*Figure 1-4: The Extensions view in VS Code with the Python extension selected.*

### A Quick Tour of VS Code

You'll spend a lot of time in VS Code, so let's learn the names of its parts. They come up all through the book.

![Figure 1-5: The VS Code window with its five main areas labeled.](assets/ch01/fig1-5-vscode-areas.png)\
*Figure 1-5: The VS Code window with its five main areas labeled.*

- The **Activity Bar** is the narrow strip of icons on the far left. Each icon changes what the Side Bar next to it shows. You used it a minute ago to open Extensions.
- The **Side Bar** sits right next to it. Most of the time it shows the **Explorer**, which lists the files in the folder you've opened.
- The **editor** is the big area in the middle. Your files open here.
- The **Panel** opens below the editor when you need it. It's where you'll find the terminal that's built into VS Code. To open it, choose **View** > **Terminal** from the menu bar.
- The **Status Bar** is the thin strip along the bottom. It shows small bits of information about what you're working on, such as which Python VS Code is using.

The terminal inside VS Code works exactly like the one you've been using. Use whichever you prefer. Whenever this book says "open a terminal," either one will do.

That's it for setup. Now let's put the two together.

## 1.6 AI Practice: Your First AI Call from Python {#s1-6}

Chatting with an AI in the terminal is fun, but you can't build anything with it. To make an AI part of your own program, your code has to talk to it. Now that Python and VS Code are ready, let's do that.

### Get the Chapter Files

Every chapter in this book has a folder of example files. You can download them all from the book's repository, [github.com/jiminelee/python-with-ai](https://github.com/jiminelee/python-with-ai). Click the green **Code** button and choose **Download ZIP**. Unzip it somewhere you'll be able to find it again, like your Documents folder. (Unzipping creates a wrapper folder such as `python-with-ai-main`, and the example files are in the `companion` folder inside it.)

In VS Code, choose **File** > **Open Folder** and open the `companion/ch01` folder. If VS Code asks whether you trust the authors of the files in this folder, click **Yes, I trust the authors**. (It asks to protect you from running code you don't know. You can trust the files from this book.)

### Meet the Notebook

In the file list on the left, click **ch01.ipynb**. It opens as a **notebook**. A notebook is a document that mixes explanations with small boxes of code called **cells**. You run the cells one at a time and see each result right below it. That makes notebooks great for learning, and we'll use them through [Chapter 9](ch09-classes.md).

![Figure 1-6: The ch01.ipynb notebook open in VS Code, with the kernel picker and a cell's Run button highlighted.](assets/ch01/fig1-6-kernel-picker.png)\
*Figure 1-6: The ch01.ipynb notebook open in VS Code, with the kernel picker and a cell's Run button highlighted.*

Before you can run anything, VS Code needs to know which Python to use. Click **Select Kernel** in the top-right corner of the notebook (or **Select Another Kernel** if you see that). Choose **Python Environments**, and pick the Python you installed from python.org in [Section 1.5](ch01-running-ai-on-your-computer.md#s1-5) (for example, Python 3.15; on macOS, look for `/Library/Frameworks/Python.framework/...`). On macOS, skip any Python labeled Homebrew or `/usr/bin/python3`—they block installing libraries with `%pip`. The **kernel** is the Python program that runs your notebook's code behind the scenes.

If VS Code says it needs to install something called **ipykernel**, click **Install**. It's a small piece that connects Python to the notebook.

> **About the code in this chapter:** You'll see lines in these cells that don't make sense yet. That's fine. For now, think of each cell as a form with a blank or two to fill in. You change a value, then run it. By [Chapter 6](ch06-functions.md), you'll be able to read the AI call, and by the end of Part 1, every line here.

### Step 1: Install the `openai` Library

A **library** is code that someone else has already written, so you don't have to write everything yourself. The first cell installs a library called `openai`. It takes care of sending your question to the AI and reading the answer that comes back.

```python
%pip install openai==3.59.0
```

To run a cell, click the **Run** button (the small triangle) to its left. The `%` at the start isn't Python syntax—it's a notebook shortcut for running an install command inside a cell. A few lines print while the library downloads.

When it's done, VS Code may ask you to restart the kernel. If it does (or prints a note in the cell output), click **Restart** in the toolbar at the top of the notebook. You don't need to run Step 1 again after restarting; move on to Step 2.

You may be wondering why it's called `openai` when we aren't using OpenAI. OpenAI is a company that lets you use its AI models over the internet. Its library has become a common way to talk to AI models in general. Ollama understands the same requests, so the same library works with Ollama too. [Section 1.7](ch01-running-ai-on-your-computer.md#s1-7) explains why that matters.

### Step 2: The Settings Cell

The next cell holds three settings:

```python
AI_BASE_URL = "http://localhost:11434/v1/"
AI_MODEL = "qwen3.5:4b"
AI_API_KEY = "ollama"  # Ollama ignores this, but the library needs some text
```

- `AI_BASE_URL` is where the AI lives. `localhost` means "this computer," and `11434` is the numbered door where Ollama waits for requests.
- `AI_MODEL` is the model to use.
- `AI_API_KEY` is a password for cloud AI services. Ollama doesn't need one, but the library insists on some text, so we give it `"ollama"`.

The text after `#` on the last line is a **comment**. It's a note for people reading the code. Python ignores everything after the `#`.

Run the cell. Nothing prints. It stores the three settings so the cells below can use them.

### Step 3: Check Your Setup

The third cell checks that everything is ready:

```python
import sys
from openai import OpenAI, APIConnectionError

print("Python version:", sys.version.split()[0])
if sys.version_info < (3, 12):
    print("-> Please install Python 3.12 or later (see Section 1.5).")

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
try:
    names = [model.id for model in client.models.list()]
except APIConnectionError:
    print("-> Can't reach Ollama. Start the Ollama app and run this again.")
else:
    print("Ollama is running.")
    if AI_MODEL in names or AI_MODEL + ":latest" in names:
        print("The model", AI_MODEL, "is ready.")
    else:
        print("-> The model", AI_MODEL, "isn't downloaded yet.")
        print("   In a terminal, run: ollama pull", AI_MODEL)
```

Run it. If everything is set up, you'll see:

```
Python version: 3.15.2
Ollama is running.
The model qwen3.5:4b is ready.
```

If something's wrong, it tells you what to fix. Any line that starts with `->` is something for you to do:

- **"Can't reach Ollama"** means Ollama isn't running. Open Ollama from the Start menu on Windows or from Applications on macOS, then run the cell again.
- **"The model qwen3.5:4b isn't downloaded yet"** means the download from [Section 1.3](ch01-running-ai-on-your-computer.md#s1-3) didn't finish. Run `ollama pull qwen3.5:4b` in a terminal, wait for `success`, and run the cell again.

### Step 4: Your First AI Call

This is the cell you've been waiting for:

```python
from openai import OpenAI

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)

response = client.responses.create(
    model=AI_MODEL,
    input="What is a library card? Answer in two sentences.",
    reasoning={"effort": "none"},  # answer right away, no long "thinking"
)
print(response.output_text)
```

Run it. After a few seconds, you'll get an answer like this:

```
A library card is an identification badge issued by a public library
that grants the holder access to borrowing materials and digital
resources. It typically requires the user to register with their full
name, address, date of birth, and social security number for tracking
purposes.
```

Congratulations. You've talked to an AI from Python, and it talked back.

Now read the answer carefully. The first sentence is fine. The second one isn't. Libraries don't ask for your Social Security number, and many countries don't have such a number at all.

The model made that up. Small models sometimes fill in gaps with things that merely sound right. Keep that in mind as you read the rest of the book. It's also the reason the finished Library Q&A shows a source for every answer.

### Change the Question

Find the line that starts with `input=`. The text between the quotation marks is the question. Try changing it to something else, like this:

```python
    input="Suggest three names for a cat that loves books.",
```

Leave the quotation marks and the comma at the end as they are. Then run the cell again. Ask it a bunch of different things. Include a length like "in five sentences" so a small model doesn't keep writing for minutes on a slower laptop. If you ask the same question twice, you'll see a different answer each time.

There's one more line worth a closer look:

```python
    reasoning={"effort": "none"},  # answer right away, no long "thinking"
```

This is the Python version of `--think=false`. It tells the model to skip thinking mode. If you delete this line and run the cell, you'll wait minutes instead of seconds. (Put the line back once you've seen it for yourself.)

## 1.7 What Just Happened? {#s1-7}

You've installed three programs, downloaded a model, and run code you don't fully understand yet. Let's step back and see how the pieces fit together.

A **program** is a list of instructions for a computer to follow. VS Code is a program. So is your web browser. The cell you ran a minute ago is a program too, even though it's only a few lines long.

Python is a language for writing those instructions, and it's also the program that carries them out. When you click Run, Python reads the cell from top to bottom and does what each line says.

An **AI model** is the file you downloaded with `ollama pull`. It holds what was learned from an enormous amount of text. Give it a few words, and it predicts the word that comes next, then the next, and so on. That's how it writes an answer.

Ollama loads the model and runs it. Ollama is also a **server**, a program that waits for requests and answers them. Most servers live far away in big data centers. This one lives on your computer, at the address from your settings cell, `http://localhost:11434` (the `/v1/` at the end of `AI_BASE_URL` points to its OpenAI-compatible API).

An **API** (application programming interface) is a set of rules one program uses to ask another program for something. Your code didn't click any buttons in Ollama. It sent a request that followed the rules, and Ollama sent back an answer that followed the same rules.

Here's the whole trip:

```mermaid
flowchart LR
    code["Your code<br/>(notebook cell)"]
    lib["openai library"]
    ollama["Ollama<br/>localhost:11434"]
    model["qwen3.5:4b<br/>model"]
    code -- "model + question" --> lib
    lib -- "request" --> ollama
    ollama --> model
    model -. "answer" .-> ollama
    ollama -. "response" .-> lib
    lib -. "response.output_text" .-> code
    subgraph computer["Your computer"]
        code
        lib
        ollama
        model
    end
```
*Figure 1-7: Your code sends the model name and question through the `openai` library to Ollama at `localhost:11434`, which runs the `qwen3.5:4b` model. The answer comes back the same way.*

Now back to the question from [Section 1.6](ch01-running-ai-on-your-computer.md#s1-6). Why use a library called `openai`?

The rules your code follows are the same rules OpenAI uses for its own cloud AI service. Ollama understands those rules too. That means the code you wrote works with both.

Say you need a bigger, smarter model than your laptop can run. You change three settings: the address (`AI_BASE_URL`), the model name (`AI_MODEL`), and the key you get from that service (`AI_API_KEY`). The code stays almost exactly the same. That's what you'll do in [Chapter 20](ch20-deploying-to-the-cloud.md), at the end of the book, when you put Library Q&A on the internet.

Until then, everything runs on your computer, and all of it is free.

## 1.8 When Something Goes Wrong {#s1-8}

Installing software frustrates almost everyone, beginners and experts alike. If something in this chapter didn't work, you're in good company. Here are the problems readers run into most often, and how to fix them.

### The terminal says it can't find `python` (or `python3`, or `ollama`)

A terminal only notices new programs when it starts. Close it, open a new one, and try again. If you're using the terminal inside VS Code, quit VS Code completely and reopen it.

If your Mac still can't find `ollama`, open the Ollama app from Applications once. The first time it runs, it offers to set up the `ollama` command. Say yes.

### The setup check cell says "Can't reach Ollama."

Ollama isn't running. Start it like any other app: from the Start menu on Windows, or from Applications on macOS. Then run the cell again. If you've restarted your computer, Ollama may not have started on its own.

### The AI call fails with a `404` or `400` error about `responses` or `reasoning`

Your copy of Ollama is too old for the API features this book uses. Download and install the latest version from [ollama.com/download](https://ollama.com/download), restart Ollama, and try again.

### `ollama pull` stalls or fails partway through

Check your internet connection and your free disk space ([Section 1.2](ch01-running-ai-on-your-computer.md#s1-2)), then run the same command again.

### Ollama's progress bar shows up as boxes

This happens with some older terminal fonts on Windows 10. It only affects what you see on the screen, and the download still works. To fix it, pick a different font in the terminal's settings.

### The first answer takes much longer than the rest

That's normal. Before its first answer, Ollama has to load the model from the disk into memory, and on a slower computer that takes a while. After that, Ollama keeps the model in memory for 5 minutes, so the next answers come faster. If you wait more than 5 minutes between questions, it loads the model again.

### A cell shows `ModuleNotFoundError: No module named 'openai'`

Python can't find the `openai` library. Run the Step 1 cell, restart the kernel if VS Code asks, and then run the cells again from the top. If that doesn't fix it, check the Status Bar or the top-right corner of the notebook. The kernel shown there should be the Python you installed in [Section 1.5](ch01-running-ai-on-your-computer.md#s1-5).

### A cell says a name like `AI_MODEL` is not defined

You ran another cell before the settings cell. Run the settings cell, then run the cell you wanted. This happens a lot with notebooks. A cell can only use what earlier cells have set up, and only if you've actually run those cells.

### Your computer slows to a crawl or seems frozen for a while

You're running low on memory. Close your browser and other apps. If it keeps happening, see "If It's Too Slow" below.

### The answer is wrong, weird, or in the wrong format

That's the model, not you. Small models make mistakes. You'll learn how to deal with them in Chapters 13 and 14. For now, try asking the question a different way.

If you hit an error that isn't listed here, copy the last line of the error message and search for it online. Chances are someone else has run into the same thing. You'll learn how to read error messages in [Chapter 8](ch08-errors-and-modules.md).

> **If It's Too Slow**
>
> On a computer with 8 GB of memory and no graphics card, a short answer can take 10 to 30 seconds, and a long one can take more than a minute. That's normal, and every example in this book will still run all the way through.
>
> If the waiting gets to you, try the smaller model, `qwen3.5:2b`. It answers about twice as fast, and every example in the book still runs to the end with it. What you give up is accuracy: its answers are wrong more often than 4b's. In Chapters 15 and 17, where the AI answers from documents, it's especially likely to add things that aren't in the guide, and now and then markers like `<think>` slip into its answers. If your answers look very different from the ones in the book, switch back to 4b and compare.
>
> 1. In a terminal, run `ollama pull qwen3.5:2b`.
> 2. In the settings cell, change `AI_MODEL = "qwen3.5:4b"` to `AI_MODEL = "qwen3.5:2b"`.
> 3. Run the settings cell, then the cell you want.
>
> Switching to the smaller model won't fix memory problems, because it only uses about 0.5 GB less. If you're short on memory, closing your browser and other apps helps more.
>
> To switch back, change the setting to `qwen3.5:4b` again.

## Summary

- An AI model is a big file that predicts words. Ollama loads that model and runs it on your computer, for free.
- You installed Python (the language), VS Code (the editor), and Ollama (the AI server), and you downloaded the `qwen3.5:4b` model.
- In a terminal, you run things by typing commands. `ollama run` starts a chat in the terminal, and `ollama pull` downloads a model.
- A notebook is a document that mixes explanations with code cells, and you run the cells one at a time.
- When something goes wrong, a small fix usually takes care of it: open a new terminal, start Ollama, or run the cells again from the top.
- Your code talks to Ollama through an API, using the `openai` library. Because Ollama follows the same rules as OpenAI's cloud service, you can later use the same code in the cloud.
- AI answers change from run to run, and they can be wrong. Always read them carefully.

## Exercises

Every exercise in this book has a difficulty rating. ★☆☆ is a quick review, ★★☆ takes some thought, and ★★★ is a small project. If you're short on time, start with the ★☆☆ ones.

1. **Ask your own questions.** ★☆☆ Change the question in your first AI call cell three times: ask for a fact, ask it to explain something you know well, and ask it to write a short story in five sentences. (Always set a length, like "in five sentences." Without one, a small model can keep writing for minutes.) Which answer was the most accurate? Did any answer include something that isn't true?

2. **Compare two models (optional if you're tight on disk space).** ★☆☆ Download `qwen3.5:2b` (about 2.7 GB), and ask both models the same question in the terminal, with `--think=false`. Which one answers faster? Which answer do you like better? (Pick a question with a clear right answer, such as "Explain what a web browser does, in three sentences.")

3. **Look around Ollama.** ★☆☆ Run `ollama list` in a terminal and check the size of each model you've downloaded. Then run `ollama --help` and read through the list of commands. Which command deletes a model you don't need anymore? (Don't run it on `qwen3.5:4b`. You'll keep using that one.)
