# Chapter 21: From Here to a Real Service

Picture your Library Q&A running on the internet, the way [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5) set it up. Ask it a question, and it finds the answer in the guide and gives it to you with its sources. Now picture this. The Willow Creek Library decides to make the service official, and 1,000 members start asking it questions every day.

What breaks first? Probably, sometime the next morning, someone says, "The file I uploaded yesterday is gone." Next it might be "Why are the answers so slow?" Or it might be this month's bill.

There's no new code in this chapter. Instead, we'll draw a map. We'll look at what lies between the service you've built and a **production service**, one that lots of people rely on. And we'll suggest an order for walking that road.

Here's what you'll learn:

- How what you built differs from a production service
- How to keep from losing data
- How to handle users and permissions
- How to keep things from breaking
- How to run a service day to day
- The problems only AI services have
- How to grow your Python skills
- What to learn first, and habits that last

Sections 21.2 through 21.7 each end with two lines. The first, **What you've already done**, points to where this book planted the seeds of that topic.
The second, **The next step**, names the official documentation to look at first.

The tools are named only as examples. A few years from now, better tools may come along, but the question each section asks will still be there.

## 21.1 What You Built and What a Real Service Needs {#s21-1}

In [Section 17.1](ch17-final-project.md#s17-1), we started by writing down what the service wouldn't do. There are no logins, uploaded files aren't kept for long, and it takes only `.txt` files. Those were boundaries we set on purpose, so we could finish a whole service within one book. The road to a production service is a matter of crossing items off that list, one by one.

| Question | Library Q&A today | A production service |
|---|---|---|
| What happens when the server restarts? | Uploaded files disappear | They're still there, in a database |
| Who's using it? | It doesn't know | It knows which users are logged in |
| What if one person uses it way too much? | The spending cap is the only way to stop them | Each person has limits on requests and cost |
| What if a code change breaks something? | Tests catch it, if you remember to run them | Tests run on every push, before anything goes live |
| What if an error happens at night? | Nobody knows | It's logged, and someone gets an alert |
| What if the answers get worse? | 16 questions score them, when you run them | Hundreds of questions, run after every change |

The table may look long, but don't let it scare you. You've already taken the first step on every row in this book. Let's follow each one in the sections below.

## 21.2 Don't Lose Your Data {#s21-2}

[Section 20.3](ch20-deploying-to-the-cloud.md#s20-3) said a free server forgets your files. When the server goes to sleep or gets redeployed, the files visitors uploaded are gone. The chat server in [Chapter 16](ch16-turning-your-ai-into-an-api.md) kept its conversations only in memory, too, so they'd go the same way. For a production service, this is the first thing to fix.

The fix is a **database**. A database is a program that keeps data safe for a long time and lets you find it quickly. It does what you did in [Chapter 7](ch07-strings-and-files.md), saving a conversation to a JSON file, but far more reliably. Even when lots of people are writing and deleting at the same time, the data doesn't get tangled.

We suggest starting with **SQLite**. It comes with Python, as the `sqlite3` module, so there's nothing to install. The whole database is a single file, so you can open it and look around.

Along the way, you'll learn **SQL**, the language for asking a database for data. SQL has stayed almost the same for decades, so once you learn it, you'll use it for a long time. One early security habit when you start writing SQL: never plug user input into a query with an f-string—use placeholders (`?`), which the `sqlite3` documentation shows right away.

As the service grows, you move to a database server like **PostgreSQL**. Then the server and the database run separately, so the data stays put no matter how many times you redeploy the server.

Vectors run into the same problem. The small vector store in [Section 15.5](ch15-embeddings-and-rag.md#s15-5) was a list. Once you have thousands of documents, comparing every single chunk and its score gets slow.

That's when you use a **vector database**, which stores vectors and quickly finds the ones that are close. You can also add an extension to PostgreSQL that stores vectors. Either way, the job is the same as the one you did yourself in [Chapter 15](ch15-embeddings-and-rag.md). Because you've built one, you'll recognize what these tools do for you when you read their documentation.

You'll also run into **document formats** beyond `.txt`. Real users upload PDFs, Word files, and spreadsheets, often with tables, headers, and scanned pages. Turning those into clean text before chunking (using a PDF or document-parsing library) is its own small engineering problem, and one of the biggest drivers of RAG quality.

Last comes **backups**. Keep your data in only one place, and you lose all of it when that place breaks. Copy it somewhere else on a regular schedule, and practice actually restoring from the copy. A backup you've never restored is a backup you can't count on.

> **What you've already done:** Saving JSON files in [Chapter 7](ch07-strings-and-files.md), the vector store in [Section 15.5](ch15-embeddings-and-rag.md#s15-5), and "A Free Server Forgets Your Files" in [Section 20.3](ch20-deploying-to-the-cloud.md#s20-3)
>
> **The next step:** The `sqlite3` module in the Python documentation, then an introductory book on SQL

## 21.3 Users and Permissions {#s21-3}

Right now, Library Q&A doesn't know who's using it. Each visitor only has a session ID. In a production service, this shows up as three problems.

The first is **logins**. The documents you upload should be visible only to you, and for that, the service has to recognize its users. We suggest not building logins yourself from scratch. Storing passwords safely and keeping people logged in are full of places where even experienced developers make mistakes. Use a well-tested library or login service, and spend your time understanding what it does for you.

The second is **rate limiting**. In [Section 20.3](ch20-deploying-to-the-cloud.md#s20-3), you set a spending cap on the OpenAI side. But that cap is a single one for the whole service.

If someone has a program pour questions in, the cap gets hit fast, and after that, no other user can get an answer either. So the server sets how many questions one person can ask per minute, and per day. It's the same idea as putting limits on file size and file count in [Section 17.5](ch17-final-project.md#s17-5).

The third is **personal information**. The documents users upload may contain names or addresses. You need to decide what you keep and for how long, tell users, and be able to delete their data when they ask. If you use a cloud AI, you should also tell users that their documents' contents go to that company (the "Where Does My Data Go?" box in [Chapter 1](ch01-running-ai-on-your-computer.md)).

> **What you've already done:** Input checks and limits in [Section 17.5](ch17-final-project.md#s17-5), keeping API keys on the server in [Section 17.5](ch17-final-project.md#s17-5), and the spending cap in [Section 20.3](ch20-deploying-to-the-cloud.md#s20-3)
>
> **The next step:** The Security chapter in the FastAPI documentation

## 21.4 Keep It from Breaking {#s21-4}

When you run a service for a long time, you keep changing the code. And it's common to fix one thing and break another. You fix uploads, and suddenly questions stop working. Checking for that by hand every time is hard.

In [Chapter 18](ch18-testing-and-evaluating.md), you wrote tests with pytest and ran them in a second, without the AI, by swapping in a fake. That's the core of it. A real service has hundreds of tests, written as the code grows: one for each rule, and one for each bug you fix, so it never comes back.

Once you have tests, you can add **continuous integration** (**CI**). Every time you push code to GitHub, another computer runs your tests automatically. If a test fails, the code doesn't get deployed. Render, in [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5), deployed your code the moment you pushed it to GitHub. CI puts a door in between, and the tests guard it.

Even if you're working alone, it's a good habit to do **code reviews**, where someone else reads your changes and gives you feedback. If you're on your own, read your code again a day later, as if someone else wrote it. Your Git history from [Section 20.4](ch20-deploying-to-the-cloud.md#s20-4) helps with that.

> **What you've already done:** Handling errors in [Chapter 8](ch08-errors-and-modules.md), Git and GitHub in [Section 20.4](ch20-deploying-to-the-cloud.md#s20-4), the code that checks results again in [Section 14.3](ch14-structured-output.md#s14-3), and tests with pytest and a fake AI in Sections 18.1 and 18.2
>
> **The next step:** Get Started in the pytest documentation, and the Testing chapter in the FastAPI documentation

## 21.5 Running It Day to Day {#s21-5}

Deploying a service isn't the end of the job. In a way, it's where the job begins. You need to know whether there were errors overnight, and whether answers are slower than usual.

The first step is **logs**. So far, we've used `print()` to see what's going on. On a server, you use the standard library's `logging` module instead. Each message gets a time and a level of importance, and you can send messages to a file or a logging service.

If you record which questions came in, how many seconds they took, and which errors happened, you can trace your way back when something goes wrong. One rule: never put API keys or personal information in your logs. Because user questions themselves can contain personal details, production services redact them or lock down log access and retention.

Next comes **monitoring**. Nobody can read every log, so you keep an eye on a few numbers instead. Watch the number of requests, the share that are errors, how long answers take, and how many tokens you use in a day.

If a number suddenly changes, you set things up so you get an **alert**. In [Section 8.5](ch08-errors-and-modules.md#s8-5), you made the code try again when Ollama was off. If it keeps failing even after retrying, it's time for a person to know.

It's also worth knowing about **containers**. You may have heard someone say, "But it works on my computer." Pinning library versions in `requirements.txt` in [Section 10.3](ch10-from-notebook-to-project.md#s10-3) was a first step toward fewer of those moments. Tools like **Docker** pack everything into one box, even the Python version and the parts of the operating system the program needs. That box runs the same way on your computer and on any cloud.

You'll rethink the server itself, too. The free server in [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5) went to sleep whenever nobody had used it for 15 minutes. For a production service, you'll look into paid servers that don't sleep, persistent disks, and ways to add more servers as your users grow. Adding servers is another reason data belongs in a shared database ([Section 21.2](ch21-from-here-to-production.md#s21-2)) rather than one server's memory. From then on, checking your costs every month is part of running the service, too.

> **What you've already done:** Waiting and trying again in [Section 8.5](ch08-errors-and-modules.md#s8-5), `requirements.txt` in [Section 10.3](ch10-from-notebook-to-project.md#s10-3), and deployment and the sleeping server in [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5)
>
> **The next step:** The Logging HOWTO in the Python documentation, and FastAPI in Containers - Docker in the FastAPI documentation

## 21.6 Problems Only AI Services Have {#s21-6}

Everything so far applies to any web service. Services that use AI have a few more problems. You've watched small models make mistakes, out in the open, all through this book, so you already know why.

### Measure Answer Quality

In [Section 18.3](ch18-testing-and-evaluating.md#s18-3), the evaluation set scored 16 out of 16 until we read the answers and found two that were wrong. Then it scored 14. In [Section 19.1](ch19-grading-comparing-and-staying-safe.md#s19-1), an AI judge caught those two without being told what to look for, and then passed a wrong answer of its own. That's what measuring answer quality looks like in practice. You keep a list of questions, sharpen the checks every time you find a mistake, check the judge too, and still read the answers yourself.

A production service keeps doing this. Its evaluation set grows to hundreds of questions, many of them taken from real user questions that got wrong answers. The judge is usually a larger cloud model, checked against a growing list of answers that people graded. Whatever you change, the prompt, the chunk size, or the model, you run the evaluation and compare, the way [Section 19.2](ch19-grading-comparing-and-staying-safe.md#s19-2) compared two models.

### Watch Out for Prompt Injection

In [Section 19.3](ch19-grading-comparing-and-staying-safe.md#s19-3), a note hidden in an uploaded file talked the model into saying the library was closed every day, and stricter instructions didn't fully stop it. There's no perfect fix yet, even with larger models. What protected other visitors was the design: an uploaded file is used only for the answers of the visitor who uploaded it ([Section 17.1](ch17-final-project.md#s17-1)).

So in a real service, you assume the model can be fooled, and you limit what a fooled model can do. Keep each person's data apart. Show where answers came from.

The same idea applies when an AI is allowed to do things, like renewing a book or sending an email. A fooled model must not be able to act on its own.

The code checks the rules, and for anything that changes something, a person confirms first. ([Appendix E](appendix-e-tool-calling.md), [Section E.6](appendix-e-tool-calling.md#sE-6), builds this check for a tool call. It's optional, and the idea doesn't depend on it.) Leave important decisions to your code and to people, not to the model. The more an AI is allowed to do, the more this principle matters.

### Handle Slowness and Cost

Chapters 15 and 17 mentioned that a long prompt can take tens of seconds before the first word appears. In [Section 17.4](ch17-final-project.md#s17-4), the page made the wait less frustrating by showing the sources first and streaming the answer. A production service adds a few more things.

It might store answers to common questions for a while and reuse them, or split the work between small and large models depending on the task. Putting fewer excerpts in the prompt makes things faster and cheaper, but the quality of the answers can drop. You make choices like these by measuring them with your evaluation set, too.

> **What you've already done:** Working around a small model's mistakes ([Section 13.4](ch13-prompts-and-conversations.md#s13-4)), the evaluation set and AI judge (Chapters 18 and 19), the injection experiment ([Section 19.3](ch19-grading-comparing-and-staying-safe.md#s19-3)), and switching models by changing settings ([Section 20.2](ch20-deploying-to-the-cloud.md#s20-2))
>
> **The next step:** The evaluation and safety guides in the official documentation of the AI service you use, then OWASP's Top 10 for Large Language Model Applications

## 21.7 Grow Your Python Skills {#s21-7}

As your service grows, a time will come when you need to know more about Python itself. This book taught only the syntax you needed to get all the way to a web service. Now it's time to branch out.

- Asynchronous programming. This is the `async` and `await` that the box in [Chapter 16](ch16-turning-your-ai-into-an-api.md) put off. It's worth learning when you need to handle many requests at once. It shows up often in FastAPI's documentation and in other people's code, so at the very least, learn to read it.
- Project structure and packages. The service in [Chapter 17](ch17-final-project.md) was a handful of files. Once you have dozens of files, you group them into folders and organize them as a **package**. You can even make your code something other people can install with `pip install`.
- Data structures and algorithms. In [Section 15.3](ch15-embeddings-and-rag.md#s15-3), you compared the question with every chunk and scored each one. What would you do with a million chunks? Data structures and algorithms answer questions like that. You'll be able to explain why some approaches are fast and others are slow.
- Reading other people's code. In [Section 9.5](ch09-classes.md#s9-5), you read the classes inside a library. Try reading the code of a well-known open source project. When you hit syntax you don't know, look it up in the official documentation. Your reading skills grow before your writing skills do, and they pull your writing skills up with them.

If you want to go further with AI itself, try building an **agent harness**. A harness is the code around a model that lets it call tools, keep track of what it has done, and keep working until a task is finished. The companion course [*Build Your Own Agent Harness*](https://jiminelee.github.io/agent-harness-course/) teaches it from scratch, one small chapter at a time, and it also runs on a small local model. Its last chapter, "The Road to Production," lists what that code leaves out on purpose, which makes a good companion to this chapter.

> **What you've already done:** Reading library code in [Section 9.5](ch09-classes.md#s9-5), reading decorators in [Section 16.2](ch16-turning-your-ai-into-an-api.md#s16-2), and the `async def` box in [Chapter 16](ch16-turning-your-ai-into-an-api.md)
>
> **The next step:** The parts of the Tutorial in the Python documentation that this book didn't cover, the `asyncio` documentation, and the Python Packaging User Guide

## 21.8 What to Learn First, and Habits That Last {#s21-8}

You don't need to learn everything at once. What sticks best is to keep growing Library Q&A and learn things in the order you get stuck on them. Still, if you'd like a guide, here's the order we'd suggest:

1. Databases ([Section 21.2](ch21-from-here-to-production.md#s21-2)). It's the first problem you'll run into, and SQL is used everywhere.
2. Tests ([Section 21.4](ch21-from-here-to-production.md#s21-4)). Keep adding to the tests from [Chapter 18](ch18-testing-and-evaluating.md). Whatever you change from then on, you can change it without worry.
3. Users and permissions ([Section 21.3](ch21-from-here-to-production.md#s21-3)). You need these before you open the service to other people.
4. The problems only AI services have ([Section 21.6](ch21-from-here-to-production.md#s21-6)). Grow the evaluation set from Chapters 18 and 19 with real questions.
5. Running it day to day ([Section 21.5](ch21-from-here-to-production.md#s21-5)). This becomes necessary on its own once you have real users.
6. Going deeper with Python ([Section 21.7](ch21-from-here-to-production.md#s21-7)). Branch out a little at a time while you do everything above.

The way to learn is the same as it's been all through this book. With each new topic, add one small feature to Library Q&A. If you're learning about databases, for example, make uploaded files stick around even after the server restarts. Build it small, run it, and check it. That works for any topic.

Finally, here's the habit we most hope you'll keep from this book: don't rely on memory, check the official documentation. AI services and libraries change fast. Someday, the code in this book will be out of date too. But reading the documentation, checking it with a little code, and catching a small model's mistakes with code that checks its work will serve you for a long time.

Think back to the day you ran your first `print()`. That was a single line of output. Now you've built a web service that reads documents and answers with its sources, and you know how to put it on the internet. You can walk the rest of the road the same way, one step at a time.

## Summary

- The road to a production service is a matter of crossing off, one by one, the list of things the service doesn't do from [Section 17.1](ch17-final-project.md#s17-1).
- Keep data in a database. Start with SQLite. A vector database is a sturdier version of what you built in [Chapter 15](ch15-embeddings-and-rag.md). A backup is trustworthy only once you've restored from it.
- Leave logins to well-tested tools, limit how many requests each person can make, and decide how long to keep personal information.
- Tests guard your code, and an evaluation set guards the quality of your answers. In tests, a fake AI takes the AI's place.
- Running a service takes logs, monitoring, and alerts. Containers give you the same setup everywhere.
- Assume that text users upload can fool the model, and limit what a fooled model can do. Leave important decisions to your code and to people, not to the model.
- Learn things in the order you get stuck on them, and each time, add a small feature to Library Q&A. And check the official documentation.
