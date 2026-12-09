# Chapter 20: Deploying to the Cloud

Library Q&A works. But it works only while your computer is on, and only for people who can reach your computer. Say a friend in another city wants to try it, or the library wants to link to it from its website. Then it has to live somewhere else: on a server that's always on, at an address anyone can open.

You'll move the service to the cloud. The surprising part is how little of the code changes. Since [Chapter 1](ch01-running-ai-on-your-computer.md), you've written every AI call with the `openai` SDK and kept the connection details in four settings. Now that pays off. You'll switch from Ollama to OpenAI by changing those settings, and you'll learn the few things that do need care when you go public.

Here's what you'll learn:

- Why a free server can't run the local model
- How to switch to OpenAI by changing the settings
- Why different services need different options, and where to handle that
- Why a free server forgets your files, and how to cap what you spend
- How to put your code on GitHub
- How to deploy to Render

This chapter is different from the others in one way: [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5) costs money, because it uses OpenAI. It also needs accounts with GitHub, Render, and OpenAI, and OpenAI wants a payment method on file before it will answer a single request ([Appendix A](appendix-a-openai.md)). If you'd rather not do that, you can stop after [Section 20.3](ch20-deploying-to-the-cloud.md#s20-3). If you finished building and testing the service in Chapters 17 through 19, you've already reached this book's main goal, so following Sections 20.4 and 20.5 is up to you.

The code for this chapter is in `companion/ch20/final/`. Set it up the way [Appendix F](appendix-f-chapter-setup.md) describes. With the `.env.example` as it is, it runs with Ollama on your own computer, exactly like [Chapter 17](ch17-final-project.md).

## 20.1 Why Can't a Free Server Run the Local Model? {#s20-1}

At the time of writing, the free web service from Render, which you'll use in [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5), gives you a sliver of a CPU and 512 MB of memory. As you saw in [Chapter 1](ch01-running-ai-on-your-computer.md), `qwen3.5:4b` uses about 4 GB of memory. That's more than eight times as much. You can't load the model onto a free server.

| Where it runs | Memory | Always online? | Cost |
|---|---|---|---|
| Your computer (Ollama) | 8 GB+ | Only when your computer is on | Free |
| Render free web server | 512 MB | Yes (sleeps after 15 min idle) | Free |
| OpenAI API | Handled by OpenAI | Yes | Pay per token |

So when you go public, you hand only the AI part off to a cloud API. Our server does the light work: taking files, searching, and sending the page. The heavy work, embedding and writing answers, is done by the big computers of a service like OpenAI. In exchange, you pay for what you use.

## 20.2 Switching to OpenAI by Changing Settings {#s20-2}

All along, the only thing that pointed your code at Ollama was `base_url` and the other settings. So when you move to OpenAI, there's no need to rewrite your code. You change the four settings. `companion/ch20/final/.env.example` holds both examples:

```
# --- Run with Ollama on your own computer (free) ---
AI_BASE_URL=http://localhost:11434/v1/
AI_MODEL=qwen3.5:4b
AI_EMBED_MODEL=nomic-embed-text
AI_API_KEY=ollama

# --- Run with OpenAI (Section 20.5; costs money) ---
# AI_BASE_URL=https://api.openai.com/v1/
# AI_MODEL=gpt-6-luna
# AI_EMBED_MODEL=text-embedding-3-small
# AI_API_KEY=your-openai-api-key
```

[Appendix A](appendix-a-openai.md) explains how to create an OpenAI account and get an API key, and covers billing and pricing. This book uses `gpt-6-luna`, which OpenAI's documentation describes as its most efficient model for high-volume work, and the embedding model `text-embedding-3-small` as examples. Model names and prices change often, so check OpenAI's models page before you use them.

```mermaid
flowchart LR
    subgraph local["Your computer (free)"]
        direction TB
        L3[".env file"] -.-> L1["main.py<br/>(same code)"]
        L1 --> L2["Ollama<br/>qwen3.5:4b<br/>nomic-embed-text"]
    end
    subgraph cloud["Render free web service<br/>(OpenAI costs money)"]
        direction TB
        C3["Environment settings<br/>on Render"] -.-> C1["main.py<br/>(same code)"]
        C1 --> C2["OpenAI API<br/>gpt-6-luna<br/>text-embedding-3-small"]
    end
    local ~~~ cloud
```
*Figure 20-1: The same code in two places. On your computer, it uses the .env file and Ollama. On Render, it uses the environment settings and OpenAI. The only thing that changes is the four settings.*

### Different Services Support Different Options

We said you only need to change the settings, but there's one catch. Every time this book called Ollama, it added a few options:

- `reasoning={"effort": "none"}` turns off the small model's thinking so you get answers faster ([Chapter 1](ch01-running-ai-on-your-computer.md)).
- `temperature=0` keeps answers steady when you're working with facts ([Chapter 14](ch14-structured-output.md)).
- The `search_query: ` and `search_document: ` prefixes are required by `nomic-embed-text`'s model card ([Chapter 15](ch15-embeddings-and-rag.md)).

But these options don't fit OpenAI's models. According to OpenAI's documentation, the values `reasoning.effort` accepts differ from model to model, and some models don't accept `none`. The documentation also says not to send `temperature` to some of the latest models (GPT-6.2 Astra and Sol). And the prefixes are a rule for `nomic-embed-text` only, so `text-embedding-3-small` doesn't need them. Each service, and each model, supports different options.

So the code in `companion/ch20/final` figures out for itself which one it's using. It's the finished Library Q&A from [Chapter 17](ch17-final-project.md), with changes in only two Python files. `settings.py` has gained one line:

```{.python filename="final/settings.py"}
"""Read the four settings. The same code runs with Ollama or a cloud API."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

AI_BASE_URL = os.environ["AI_BASE_URL"]
AI_MODEL = os.environ["AI_MODEL"]
AI_EMBED_MODEL = os.environ["AI_EMBED_MODEL"]
AI_API_KEY = os.environ["AI_API_KEY"]

# Ollama listens on port 11434. Section 20.2 explains why we check.
USE_OLLAMA = ":11434" in AI_BASE_URL

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
```

Ollama uses port 11434. If the address has `:11434` in it, the code assumes it's Ollama. Then `ai.py`, where the code that calls the AI is gathered, looks at this value:

```{.python filename="final/ai.py"}
from collections.abc import Iterator

from settings import AI_EMBED_MODEL, AI_MODEL, USE_OLLAMA, client

# nomic-embed-text's model card asks for these prefixes (Chapter 15).
PREFIXES = {"query": "search_query: ", "document": "search_document: "}


def embed(texts: list[str], kind: str) -> list[list[float]]:
    if USE_OLLAMA:
        texts = [PREFIXES[kind] + text for text in texts]
    response = client.embeddings.create(model=AI_EMBED_MODEL, input=texts)
    return [item.embedding for item in response.data]


def stream_answer(instructions: str, prompt: str) -> Iterator[str]:
    if USE_OLLAMA:
        stream = client.responses.create(
            model=AI_MODEL,
            instructions=instructions,
            input=prompt,
            temperature=0,
            reasoning={"effort": "none"},
            stream=True,
        )
    else:
        # Newer cloud models pick these settings themselves (Section 20.2).
        stream = client.responses.create(
            model=AI_MODEL,
            instructions=instructions,
            input=prompt,
            stream=True,
        )
    for event in stream:
        if event.type == "response.output_text.delta":
            yield event.delta
```

- `embed()` adds the prefixes only when it's Ollama.
- `stream_answer()` adds `temperature` and `reasoning` only when it's Ollama. In the cloud, it leaves both out and goes with the model's defaults.

Because `ai.py` is the only place that calls the AI, this difference could be handled in that one place. It's the same idea as [Chapter 15](ch15-embeddings-and-rag.md)'s rule about keeping the prefixes in a single function. The rest of the code (`qa.py`, `main.py`, and the page) doesn't know which AI it's using, and it doesn't need to.

Checking the port is a simple rule of thumb, and it has limits. If you ever run Ollama on a different port, or switch to another local server that speaks the OpenAI API, the check won't recognize it. When that happens, change the one line that sets `USE_OLLAMA` to fit your setup. Because the decision lives in that single line, it's the only place you'd need to touch.

> **Defaults Have Costs Too**
>
> The default `reasoning.effort` for `gpt-6-luna` is `medium`. According to OpenAI's documentation, the **reasoning tokens** a model uses to think before it answers are billed as output tokens. So for the same question, the more the model thinks, the more it costs and the slower the answer. For work like ours, reading excerpts and answering briefly, turning it down to `low` may be enough. [Appendix A](appendix-a-openai.md) covers this setting.

### A New Embedding Model Means New Vectors

Remember the box in [Section 15.2](ch15-embeddings-and-rag.md#s15-2): vectors made by different embedding models can't be compared. `nomic-embed-text`'s vectors have 768 numbers, while `text-embedding-3-small`'s vectors have 1,536—they don't even have the same length. That's why you can't save the vectors you made locally to a file and take them to the cloud.

Our service embeds the guide fresh every time the server starts ([Section 17.2](ch17-final-project.md#s17-2)). So changing the embedding model doesn't take any extra work. The guide is only 17 chunks, so this takes a few seconds and costs very little at OpenAI's prices. A service with many documents would store its vectors in a database and rebuild them all at once when it switches models.

> **Where Your Visitors' Text Goes**
>
> With Ollama, everything stayed on your computer ([Chapter 1](ch01-running-ai-on-your-computer.md)). With OpenAI, it doesn't. Every question, the text of every uploaded file, and the excerpts from the guide are sent to OpenAI's computers and handled under OpenAI's data policy. Once the service is public, strangers can type anything into it. Tell visitors on the page that their text goes to a cloud AI, and don't upload anything private yourself while you test. [Section A.8](appendix-a-openai.md#sA-8) in [Appendix A](appendix-a-openai.md) covers where to check OpenAI's data policy.

## 20.3 A Free Server Forgets Your Files {#s20-3}

According to Render's documentation, a free web service goes to sleep after 15 minutes without a request, and takes about a minute to wake up again. When we checked while writing this book, it took 28 seconds. And every time it goes to sleep, restarts, or gets redeployed, the server's file system goes back to how it started. You can't attach a persistent disk to a free service, either.

Our service planned for this from the start:

- *The guide goes into the repository, with the code.* `data/guide/` is deployed with the code, so it's still there every time the server wakes up. The server reads it when it starts and builds the vectors.
- *Files visitors upload are kept only in memory.* When the server goes to sleep, they're gone. That's what "What it doesn't do" in the design ([Section 17.1](ch17-final-project.md#s17-1)) was about. If you add a note on the page that files are kept only for a while, visitors won't be caught off guard.

### Set a Spending Limit

Anyone can use an address you've made public ([Section 17.5](ch17-final-project.md#s17-5)). So the first thing to do, on OpenAI's side, is set a monthly **hard spend limit**—start small, with a few US dollars. Follow the step-by-step instructions in [Section A.2](appendix-a-openai.md#sA-2), "Billing and Spending Limits," in [Appendix A](appendix-a-openai.md) (which also covers loading prepaid credit onto a new account).

Once the limit is reached, later requests are turned down with a 429 error. OpenAI's documentation warns that the limit doesn't take effect instantly, so you may go slightly over.

Let's get a rough sense of the cost. One question to our service, counting the instructions, three excerpts, and the question, comes to roughly 1,000 input tokens. The answers are short.

At the time of writing, `gpt-6-luna` costs a fraction of a dollar per million tokens. The exact prices are in [Section A.4](appendix-a-openai.md#sA-4) of [Appendix A](appendix-a-openai.md). Even with a few hundred output tokens for the answer and the reasoning, one question costs a small fraction of a cent. Embedding the question costs far less than that.

Testing it by yourself costs next to nothing, but it's a different story if someone has a program pour questions into it. The cap is for that moment. You can see how much you've actually spent on the usage page of the OpenAI dashboard ([Appendix A](appendix-a-openai.md)).

## 20.4 [Optional] Putting Your Code on GitHub {#s20-4}

Render doesn't take files from your computer. It takes them from a GitHub repository, builds a server from them, and runs it. So before you can deploy, your code has to be on GitHub. You'll also use Git for the rest of your programming life, so it's worth the half hour. If you're not going to deploy, you can skip this section and [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5).

Sooner or later, while you're changing code, you'll hit a moment of "but it worked yesterday." You could copy your files as `main_final.py`, `main_final2.py`, and `main_real_final.py`, but before long you won't know which is which.

**Git** is a program that keeps a history of changes to your files. You can save the state of your files at any moment, see what changed, and go back to an earlier state when you need to. **GitHub** is a service that keeps your Git history on the internet. You can download it onto another computer, share it, or, as in the next section, let a cloud service fetch it. This book's example repository is on GitHub too.

### Installing Git and First-Time Setup

Install Git for your system from [git-scm.com/downloads](https://git-scm.com/downloads). When it's installed, restart VS Code and check it in the terminal:

```bash
git --version
```

If you see a version number, you're set. On macOS, the first time you run `git`, a window may ask whether to install the "command line developer tools." Click **Install**, and when it's done, type the command again.

Before your first commit, set the name and email that Git records in your history. These aren't login details. They're the name recorded next to each change you make.

```bash
git config --global user.name "Sam Lee"
git config --global user.email "sam@example.com"
```

Replace `"Sam Lee"` and `"sam@example.com"` with your own name and email. GitHub shows this email next to your commits, and a public repository is visible to everyone. If you'd rather keep your address private, GitHub's email settings can give you a private address to use here.

### Making a Folder of Your Own

You'll deploy the finished service from [Chapter 20](ch20-deploying-to-the-cloud.md), `companion/ch20/final`. Don't turn that folder into a repository where it sits. It's inside the book's repository already, and a Git repository inside another one gets confusing fast. Instead, copy it:

1. In your file manager, copy the `final` folder out of `companion/ch20/` to somewhere else, such as your Documents folder.
2. Rename the copy `library-qa`.
3. In VS Code, choose **File** > **Open Folder** and open `library-qa`. Open a terminal with **View** > **Terminal**.

Because your copy holds only this one project, the repository's top level will be the service itself, with `main.py` and `requirements.txt` right there. That keeps Render's settings simple in the next section.

If you've already run the service locally, your copy may also have a `.env` file (with a real key in it, if you tried OpenAI) and a `.venv` folder. Leave them. The next step makes sure Git ignores them.

### Creating a Repository and Making Your First Commit

A folder whose history Git tracks is called a **repository**. Let's turn `library-qa` into one:

```
git init
git status
```

```
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.env.example
	.gitignore
	.python-version
	README.md
	ai.py
	chunking.py
	data/
	main.py
	models.py
	qa.py
	requirements.txt
	settings.py
	vector_store.py
	web/

nothing added to commit but untracked files present (use "git add" to track)
```

`git status` shows where things stand right now. The `main` on the first line is the name of the default **branch** (a separate line of history). Depending on your Git settings, it may say `master` instead. This book uses only one branch, so either is fine. Below that is a list of files that aren't in the history yet.

Look at what's missing from that list: `.env` and `.venv`. That's thanks to the `.gitignore` file, which is a list of files for Git to ignore. This folder comes with one:

```
# Your settings and keys. Never commit these.
.env

# Python
__pycache__/
*.pyc
.venv/
```

`.env` holds your secret settings, and `.venv` is something you can always rebuild, so neither goes into the history. This is the moment that matters. Once a key has been uploaded to GitHub, someone may have copied it already, even if you delete it later. Make a habit of checking that `.env` isn't on the list before you commit.

Now let's record the first entry in the history:

```
git add .
git commit -m "First version of Library Q&A"
git log --oneline
```

```
16be116 First version of Library Q&A
```

- `git add .` picks every file in the current folder (except the ignored ones) to go into the next entry.
- `git commit -m "..."` records the current state of the files you picked. One of these entries is called a **commit**, and after `-m` you write a short note about what you did.
- `git log --oneline` lists your commits, one per line. The letters and numbers at the start are a unique ID that every commit gets, and yours will be different.

Here's one more check that costs nothing. Ask Git whether it's tracking a file called `.env`:

```
git ls-files .env
```

If nothing prints, `.env` isn't in your repository. If it prints `.env`, stop. Don't go any further until you've fixed `.gitignore` (and, if a real key was in it, revoked that key, as in [Section 17.5](ch17-final-project.md#s17-5)).

### Putting It on GitHub

You need a GitHub account for this part. You can make one for free at [github.com](https://github.com). Then you can upload your repository straight from VS Code:

1. Open the Command Palette (Ctrl+Shift+P on Windows, Cmd+Shift+P on macOS).
2. Type **Publish to GitHub** and choose it.
3. If it asks you to sign in to GitHub, do it in your browser, then come back to VS Code.
4. Name the repository (`library-qa` is fine), and choose **Publish to GitHub private repository**.

Choose private. Anyone in the world can see a public repository, and Render can read a private one once you connect your GitHub account to it. VS Code creates the repository on GitHub and uploads your commit.

Open your repository's page on github.com and look at the file list. You should see `main.py`, `requirements.txt`, the `data` and `web` folders, and `.env.example`. You should not see `.env`.

### Changing Code Later

From now on, the routine for every change is the same:

```
git status
git add .
git commit -m "Change the page heading"
git push
```

`git push` sends your new commits to GitHub. In VS Code, you can do the same with buttons. Click the **Source Control** icon in the Activity Bar on the left, type a message, click **Commit**, and then click **Sync Changes**. In [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5), Render watches your repository, and every push redeploys your service.

> **If Git asks for a password.** GitHub doesn't accept your account password on the command line. If `git push` asks for one, use VS Code's **Sync Changes** button instead, or follow GitHub's documentation for signing in with a browser or a token. Never paste a token into a file in your project.

## 20.5 [Optional] AI Practice: Deploying to Render {#s20-5}

In this section, you'll put Library Q&A on the internet. Following along costs money, because this section uses OpenAI. It's fine to skip it. Your code needs to be on GitHub first ([Section 20.4](ch20-deploying-to-the-cloud.md#s20-4)). If you finished building and testing the service in Chapters 17 through 19, you've already reached this book's main goal. This section is a guide that shows how you'd put the service out into the world. If the build or the first request fails, read the log in Render's dashboard first, then check [Appendix B](appendix-b-error-dictionary.md), Sections B.2 and B.5.

**Render** is a cloud service that takes the code from a GitHub repository you connect and builds a server from it. You can run one web service for free (with the limits in [Section 20.3](ch20-deploying-to-the-cloud.md#s20-3)). The cost comes from OpenAI, not Render.

> These steps were written from the official documentation for Render and OpenAI, and checked with a real deployment on November 27, 2026. Screens and menu names may change. If yours look different, follow each service's documentation.

### Getting Ready

1. Make an OpenAI API key, and set the spending limit from [Section 20.3](ch20-deploying-to-the-cloud.md#s20-3) ([Appendix A](appendix-a-openai.md)).
2. Have your `library-qa` repository on GitHub, with no `.env` in it ([Section 20.4](ch20-deploying-to-the-cloud.md#s20-4)). If you'd rather skip that section, you can copy (fork) this book's repository to your own account and use that. You'll set one extra field, **Root Directory**, below.
3. The `final` folder has a `.python-version` file with `3.13` in it. According to Render's documentation, this file sets the server's Python version. It matches the version this book was tested with.

### Creating a Web Service on Render

1. Sign up for Render, and on the dashboard, click **New** > **Web Service**.
2. Under **Git Provider**, connect GitHub and choose your repository. (The first time, Render asks which of your repositories it may see. Choosing only `library-qa` is enough.)
3. Fill in the settings:

| Field | Value |
|---|---|
| **Name** | Any name you like (it's used in the address, `name.onrender.com`) |
| **Language** | `Python 3` |
| **Root Directory** | Leave it empty if `main.py` is at the top of your repository, as in `library-qa`. If you forked this book's repository, enter `companion/ch20/final` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Plan** | **Free** |

4. Under **Advanced**, or on the service's **Environment** page, add the four OpenAI settings from [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2) (`AI_BASE_URL`, `AI_MODEL`, `AI_EMBED_MODEL`, `AI_API_KEY`) with **Add variable**—without `#` or quotes around the values. Put your OpenAI key in `AI_API_KEY`. Enter the key only on this page, never in your code or on GitHub. (Since there's no `.env` file on Render, `load_dotenv()` quietly does nothing and `os.environ` reads the variables you entered here.)

The **Build Command** is the same command you used in [Chapter 10](ch10-from-notebook-to-project.md) to install libraries from `requirements.txt`. The **Start Command** is the command that starts the server. The `fastapi dev` you've been using is for development, so, as Render's documentation suggests, it runs the server program Uvicorn directly (installed automatically with `fastapi[standard]`). `main:app` means "the `app` in the file `main.py`." `--host 0.0.0.0` means "take requests from outside, too," and `$PORT` is the port number Render assigns.

Before clicking **Deploy web service**, you can check that the same start command works on your own computer (with your virtual environment activated in `companion/ch20/final/`). Put Render's default port number, `10000`, where `$PORT` goes, and run it:

```
uvicorn main:app --host 0.0.0.0 --port 10000
```

If Library Q&A opens at `http://127.0.0.1:10000`, the start command is fine. (On Windows, a Firewall pop-up may ask whether to allow Python. You can cancel it for this local check.) Then press **Ctrl+C** in the terminal to stop the local test server.

5. Click **Deploy web service**.

### Opening the Deployed Service

When the deployment finishes, an address like `https://name.onrender.com` appears on the dashboard. Open it.

Even with your computer turned off, and even when a friend in another country opens the address, Library Q&A answers. This time, it's OpenAI's model answering, not Ollama. And between running `companion/ch20/final` locally and deploying it to Render, you changed only the settings, not a single line of code.

Do a quick three-step check on your live URL. Ask a guide question ("When does the library open?"), upload `houseplants.txt` (in `companion/ch17/sample_documents/`) and ask about the fern, and try uploading a non-`.txt` file to confirm it's turned down.

### If You Get Stuck

Because `qa.py` embeds the 17 guide chunks when the server starts, any settings or OpenAI problem makes the deploy fail before the page ever opens. On Render's free plan, each wake-up from sleep re-embeds the guide too, so hitting your spend limit while asleep stops the server from waking up. Click the **Logs** tab on your Render service page. It shows the same text you'd see in your own terminal. Scroll to the bottom and read the last line first, as you've done since [Chapter 2](ch02-values-and-variables.md). Here's what the end of the log looks like when one of the four settings is missing. We reproduced it by starting the server on our own computer with no `.env`:

```
  File ".../library-qa/settings.py", line 11, in <module>
    AI_BASE_URL = os.environ["AI_BASE_URL"]
                  ~~~~~~~~~~^^^^^^^^^^^^^^^^
  File "<frozen os>", line 717, in __getitem__
KeyError: 'AI_BASE_URL'
```

It's the same `KeyError` you met in Chapter 10. The traceback above it names the file and line that asked for the setting. Here's what the most common last lines mean:

- `KeyError: 'AI_BASE_URL'` (or another variable name): One of the four environment variables is missing or misspelled on Render's **Environment** page.
- `AuthenticationError`: `AI_API_KEY` is wrong, revoked, or has an extra space.
- `RateLimitError`: Your OpenAI account has no credit loaded or has already hit its spend limit (Appendix A).
- `No such file or directory: 'requirements.txt'`: **Root Directory** doesn't point to the folder containing `main.py` and `requirements.txt` (such as `companion/ch20/final`).

A few things to keep in mind:

- If nobody uses it for 15 minutes, the server goes to sleep. The next visitor may have to wait up to about a minute while it wakes up.
- When the server goes to sleep, uploaded files are gone (Section 20.3).
- Everything visitors type goes to OpenAI (the box in Section 20.2). Don't upload anything private.
- FastAPI's interactive `/docs` page (`https://name.onrender.com/docs`) is public too—in a production service, you'd disable it or put it behind a login.
- When you change the code and push it to GitHub (Section 20.4), Render redeploys it on its own.
- When you're done with the service, delete it from the Render dashboard. And revoke any OpenAI key you aren't using.

You started out learning Python from the very beginning. Now you've built a web service that reads documents and answers with its sources, checked how well it answers, and put it on the internet. There's still a way to go before it becomes a service lots of people trust and use every day. Chapter 21 draws you a map of that road.

## Summary

- You can't run the local model on a free server, so when you go public, you hand the AI off to a cloud API. You only need to change the four settings.
- Each service and model supports different options. Gather the code that calls the AI in one place, and handle the differences there.
- When you change the embedding model, rebuild the vectors.
- A free server forgets your files and goes to sleep when nobody uses it. Keep the files the service needs in the repository.
- Anyone can use a public address. Set a spending limit before you share it.
- Git keeps a history of your changes, and `.gitignore` keeps `.env` out of it. Check with `git ls-files .env` before you push, and push to a private GitHub repository.
- On Render, you connect a GitHub repository, set the build and start commands, and put the settings in its environment. The key stays on the server.

## Exercises

1. **What changed?** ★☆☆ Compare `companion/ch17/final` with `companion/ch20/final`. In VS Code, select two files with the same name in the Explorer (hold **Ctrl**, or **Command** on a Mac), right-click, and choose **Compare Selected**. List every line that differs, and say in one sentence why each one is there. Which files are exactly the same?

2. **What does it cost?** ★★☆ Suppose each question uses about 1,500 input tokens and 100 output tokens, and `gpt-6-luna` costs \$0.10 per million input tokens and \$0.50 per million output tokens (the prices in Section A.4 at the time of writing). Write a short Python program that prints how much 1,000 questions would cost, and how many questions \$1 would pay for. (Real costs also include reasoning tokens and embeddings. Check the usage page of the OpenAI dashboard for actual numbers.)

3. **Watch it sleep (only if you deployed).** ★☆☆ Open your deployed service, upload `houseplants.txt` (it's in `companion/ch17/sample_documents/`), and ask about it. Leave it alone for more than 15 minutes, then open it again. Time how long the first page takes to appear, and check what happened to your file. Which part of Section 20.3 did you see happen?
