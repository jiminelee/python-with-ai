# Appendix G: Glossary

This is a list of the terms the book defines, in alphabetical order. Each entry ends with the section where the term first appears, so you can go back and read the full explanation.

## A

**activate**: To switch on a virtual environment so that `python` and `pip` use its private copy of Python and its libraries. [Section 10.3](ch10-from-notebook-to-project.md#s10-3).

**API** (application programming interface): A set of rules one program uses to ask another program for something. [Section 1.7](ch01-running-ai-on-your-computer.md#s1-7).

**API documentation**: The page where a service explains which addresses and options its API has. [Section 11.4](ch11-the-internet-and-apis.md#s11-4).

**API key**: A secret string that identifies you to a cloud service, which uses it to check who you are and to bill you. [Section 11.5](ch11-the-internet-and-apis.md#s11-5).

**argument**: A value you hand to a function when you call it. [Section 6.2](ch06-functions.md#s6-2).

**array**: JSON's word for a list. [Section 5.3](ch05-dictionaries-and-data-structures.md#s5-3).

**attribute**: A variable that belongs to an object, like the `title` of a `Book`. [Section 9.2](ch09-classes.md#s9-2).

## B

**backend**: The part of a web service that calls the AI, remembers conversations, and enforces the rules. [Section 16.1](ch16-turning-your-ai-into-an-api.md#s16-1).

**backups**: Copies of your data kept somewhere else, so you can recover from a mistake or a crash. [Section 21.2](ch21-from-here-to-production.md#s21-2).

**base64**: A way of writing any data, such as an image, using only 64 ordinary characters. [Section 14.4](ch14-structured-output.md#s14-4).

**body**: The data a request carries, which goes after the headers rather than in the URL. [Section 11.2](ch11-the-internet-and-apis.md#s11-2).

**Boolean** (or **bool**): A value that is either `True` or `False`. [Section 3.1](ch03-making-decisions.md#s3-1).

**branch**: A separate line of history in Git. [Section 20.4](ch20-deploying-to-the-cloud.md#s20-4).

**bytes**: A value made of raw bytes instead of text. Uploaded files arrive this way. [Section 18.2](ch18-testing-and-evaluating.md#s18-2).

## C

**call**: To run a function by writing its name followed by parentheses. [Section 6.1](ch06-functions.md#s6-1).

**cell**: A small box of code in a notebook that you run on its own. [Section 1.6](ch01-running-ai-on-your-computer.md#s1-6).

**child class**: A class that inherits from another class. [Section 9.4](ch09-classes.md#s9-4).

**chunk**: A piece cut out of a longer document so it can be searched and sent to the AI on its own. [Section 15.4](ch15-embeddings-and-rag.md#s15-4).

**chunking**: The cutting of a document into chunks. [Section 15.4](ch15-embeddings-and-rag.md#s15-4).

**class**: A blueprint that says what data a kind of thing holds and what it can do. [Section 9.1](ch09-classes.md#s9-1).

**client**: The object in your code that connects to the AI server. [Section 6.6](ch06-functions.md#s6-6).

**code block**: A group of lines indented to the same depth. [Section 3.3](ch03-making-decisions.md#s3-3).

**code editor**: The app where you write and run code, such as VS Code. [Section 1.5](ch01-running-ai-on-your-computer.md#s1-5).

**commit**: One saved entry in Git's history, with a short note about what changed. [Section 20.4](ch20-deploying-to-the-cloud.md#s20-4).

**comment**: Text after `#` that Python ignores, written for human readers. [Section 1.6](ch01-running-ai-on-your-computer.md#s1-6).

**context length**: Another name for the context window. [Section 12.5](ch12-openai-compatible-api-basics.md#s12-5).

**context window**: The limit on how many tokens a model can handle at once, counting the instructions, the conversation, the question, and the answer. [Section 12.5](ch12-openai-compatible-api-basics.md#s12-5).

**continuous integration** (CI): A service that runs your tests automatically every time you change the code. [Section 21.4](ch21-from-here-to-production.md#s21-4).

**cosine similarity**: A score for how close two vectors point to each other, used to find the chunks most like a question. [Section 15.3](ch15-embeddings-and-rag.md#s15-3).

**CORS** (cross-origin resource sharing): The browser rule that stops a page from one address from calling a server at another address unless that server allows it. [Section 16.8](ch16-turning-your-ai-into-an-api.md#s16-8).

**CSV** (comma-separated values): A text file that stores a table, with commas between the columns. [Section 7.4](ch07-strings-and-files.md#s7-4).

## D

**data URL**: A string that carries a whole file, such as an image, inside it. It starts with something like `data:image/png;base64,`. [Section 14.4](ch14-structured-output.md#s14-4).

**database**: A program that stores data on disk and finds it again quickly, even after a restart. [Section 21.2](ch21-from-here-to-production.md#s21-2).

**decorator**: A line starting with `@` right above a function that changes how the function is used. [Section 9.5](ch09-classes.md#s9-5).

**default value**: The value a parameter takes when you leave its argument out. [Section 6.3](ch06-functions.md#s6-3).

**dictionary**: A collection of keys paired with values. [Section 5.1](ch05-dictionaries-and-data-structures.md#s5-1).

**docstring**: A note in triple quotes at the top of a module or function, which `help()` shows. [Section 8.4](ch08-errors-and-modules.md#s8-4).

## E

**element**: One value in a list. [Section 4.1](ch04-lists-and-loops.md#s4-1).

**embedding**: Text turned into a list of numbers that captures its meaning. [Section 15.2](ch15-embeddings-and-rag.md#s15-2).

**embedding model**: A model that turns text into embeddings, as opposed to one that writes answers. [Section 15.2](ch15-embeddings-and-rag.md#s15-2).

**encoding**: The set of rules for which letter becomes which number. [Section 7.3](ch07-strings-and-files.md#s7-3).

**endpoint**: An address on a server bundled with the function that handles requests to it. [Section 16.2](ch16-turning-your-ai-into-an-api.md#s16-2).

**environment variable**: A setting given to a program from outside it, such as through a `.env` file. [Section 10.4](ch10-from-notebook-to-project.md#s10-4).

**error message**: The text Python prints when something goes wrong. [Section 2.1](ch02-values-and-variables.md#s2-1).

**evaluation set**: A list of questions along with what each answer must contain, used to score a service. [Section 18.3](ch18-testing-and-evaluating.md#s18-3).

**event**: One piece that comes out of a stream. [Section 13.5](ch13-prompts-and-conversations.md#s13-5).

**exception**: An error that happens while a program is running. [Section 8.2](ch08-errors-and-modules.md#s8-2).

**exception handling**: Dealing with exceptions in your code with `try` and `except`. [Section 8.2](ch08-errors-and-modules.md#s8-2).

**extension**: An add-on that teaches VS Code something new. [Section 1.5](ch01-running-ai-on-your-computer.md#s1-5).

## F

**f-string**: A string with an `f` in front that puts the values of variables into the text. [Section 2.4](ch02-values-and-variables.md#s2-4).

**FastAPI**: The Python library this book uses to build a web server. [Section 16.1](ch16-turning-your-ai-into-an-api.md#s16-1).

**few-shot prompting**: Showing the AI a few examples of what you want inside the prompt. [Section 13.4](ch13-prompts-and-conversations.md#s13-4).

**floating-point number** (or **float**): A number with a decimal point. [Section 2.2](ch02-values-and-variables.md#s2-2).

**for loop**: A loop that takes the values of an iterable one at a time. [Section 4.3](ch04-lists-and-loops.md#s4-3).

**form data**: The way a browser sends a file or form fields to a server. [Section 17.2](ch17-final-project.md#s17-2).

**frontend**: The screen people look at and click on. [Section 16.1](ch16-turning-your-ai-into-an-api.md#s16-1).

**function**: A named piece of code you can run again and again by calling it. [Section 2.1](ch02-values-and-variables.md#s2-1).

## G

**generator**: What you get back from a function that has `yield` in it. It produces values one at a time. [Section 13.5](ch13-prompts-and-conversations.md#s13-5).

**Git**: A program that keeps a history of changes to your files. [Section 20.4](ch20-deploying-to-the-cloud.md#s20-4).

**GitHub**: A service that keeps your Git history on the internet. [Section 20.4](ch20-deploying-to-the-cloud.md#s20-4).

**global variable**: A variable defined outside any function, visible everywhere. [Section 6.4](ch06-functions.md#s6-4).

## H

**hard spend limit**: A cap on your monthly bill that your cloud account enforces by refusing requests once it's reached. [Section 20.3](ch20-deploying-to-the-cloud.md#s20-3).

**headers**: Extra labeled information that comes with a request or a response, besides the body. [Section 11.5](ch11-the-internet-and-apis.md#s11-5).

**hold**: A request from a member to borrow an item next. [Chapter 3](ch03-making-decisions.md).

**host**: The part of a URL that names the computer to contact. [Section 11.2](ch11-the-internet-and-apis.md#s11-2).

**HTTP**: The rules that requests and responses on the web follow. [Section 11.1](ch11-the-internet-and-apis.md#s11-1).

## I

**index**: The number that says where an element sits in a list, starting at 0. [Section 4.1](ch04-lists-and-loops.md#s4-1).

**infinite loop**: A loop whose condition never becomes false, so it never ends. [Section 4.4](ch04-lists-and-loops.md#s4-4).

**inheritance**: Making a new class that starts with everything another class has. [Section 9.4](ch09-classes.md#s9-4).

**instructions**: This book's short name for a system prompt. [Section 6.6](ch06-functions.md#s6-6).

**integer** (or **int**): A whole number with no decimal point. [Section 2.2](ch02-values-and-variables.md#s2-2).

**iterable**: Anything a `for` loop can take values out of one at a time. [Section 4.3](ch04-lists-and-loops.md#s4-3).

**iterator**: Something that produces values one at a time. [Section 13.5](ch13-prompts-and-conversations.md#s13-5).

## J

**JSON** (JavaScript Object Notation): A text format for data that looks almost exactly like nested dictionaries and lists. [Section 5.3](ch05-dictionaries-and-data-structures.md#s5-3).

**JSON schema**: A description of the shape an answer must have, which the AI is asked to follow. [Section 14.2](ch14-structured-output.md#s14-2).

## K

**kernel**: The Python program that runs a notebook's code behind the scenes. [Section 1.6](ch01-running-ai-on-your-computer.md#s1-6).

**keyword argument**: An argument you pass by name, like `model="qwen3.5:4b"`. [Section 6.3](ch06-functions.md#s6-3).

**keys**: The names in a dictionary that you look values up by. [Section 5.1](ch05-dictionaries-and-data-structures.md#s5-1).

## L

**large language model** (LLM): The kind of AI model that reads and writes text, like the one you've used all along. [Section 19.1](ch19-grading-comparing-and-staying-safe.md#s19-1).

**library**: Code someone else has written that you can bring into your own program. [Section 1.6](ch01-running-ai-on-your-computer.md#s1-6).

**list**: A collection that holds several values in order. [Section 4.1](ch04-lists-and-loops.md#s4-1).

**list comprehension**: A loop written inside square brackets that builds a new list. [Section 4.5](ch04-lists-and-loops.md#s4-5).

**LLM as a judge**: Using one AI model to grade the answers of another. [Section 19.1](ch19-grading-comparing-and-staying-safe.md#s19-1).

**local variable**: A variable that lives only inside the function that made it. [Section 6.4](ch06-functions.md#s6-4).

## M

**max_output_tokens**: The setting that caps how many tokens an answer can use. [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6).

**method**: A function that belongs to a particular value, called with a dot, like `shelf.append(...)`. [Section 4.2](ch04-lists-and-loops.md#s4-2).

**method chaining**: Calling one method right after another on the result, like `text.strip().lower()`. [Section 7.1](ch07-strings-and-files.md#s7-1).

**model card**: The description that comes with a model, including how to use it. [Section 15.2](ch15-embeddings-and-rag.md#s15-2).

**module**: A `.py` file you can `import`. [Section 8.4](ch08-errors-and-modules.md#s8-4).

## N

**nesting**: Putting one structure inside another of the same or a different kind, such as an `if` inside an `if`. [Section 3.3](ch03-making-decisions.md#s3-3).

**nested structure**: A structure with one type inside another, such as a list of dictionaries. [Section 5.3](ch05-dictionaries-and-data-structures.md#s5-3).

**notebook**: A document that mixes explanations with code cells you run one at a time. [Section 1.6](ch01-running-ai-on-your-computer.md#s1-6).

## O

**object**: A real thing made from a class. In JSON, the word means a dictionary. [Section 9.1](ch09-classes.md#s9-1).

**OpenAI-compatible**: Following the same rules as the OpenAI API, so the same code works with either. [Section 12.1](ch12-openai-compatible-api-basics.md#s12-1).

## P

**parameter**: A name inside a function's parentheses that receives a value when the function is called. [Section 6.2](ch06-functions.md#s6-2).

**parameters** (of a model): The numbers a model learned during training. [Section 1.3](ch01-running-ai-on-your-computer.md#s1-3).

**parent class**: A class that another class inherits from. [Section 9.4](ch09-classes.md#s9-4).

**path**: The part of a URL after the host that says which page or resource you want. [Section 11.2](ch11-the-internet-and-apis.md#s11-2).

**path parameter**: A part of an endpoint's address in curly braces that changes from request to request, like `{day}`. [Section 16.2](ch16-turning-your-ai-into-an-api.md#s16-2).

**pip**: The program that installs Python libraries. [Section 10.3](ch10-from-notebook-to-project.md#s10-3).

**port**: A number that says which door on a computer to go through. [Section 11.2](ch11-the-internet-and-apis.md#s11-2).

**program**: A list of instructions for a computer to follow. [Section 1.7](ch01-running-ai-on-your-computer.md#s1-7).

**prompt**: The text you send to an AI. [Section 2.6](ch02-values-and-variables.md#s2-6).

**prompt injection**: Hiding instructions inside data to steer an AI. [Section 19.3](ch19-grading-comparing-and-staying-safe.md#s19-3).

**prompt template**: An f-string with blanks that you fill in to build a prompt. [Section 2.6](ch02-values-and-variables.md#s2-6).

**Pydantic**: A library that lets you define the shape of data as a Python class and checks whether data fits it. [Section 14.3](ch14-structured-output.md#s14-3).

**pytest**: A tool that finds your tests, runs them, and reports which passed. [Section 18.1](ch18-testing-and-evaluating.md#s18-1).

## Q

**quantization**: Storing each of a model's parameters in a smaller slot to shrink the model, at some cost in quality. [Section 12.4](ch12-openai-compatible-api-basics.md#s12-4).

**query string**: The part of a URL after `?` that carries `name=value` pairs. [Section 11.2](ch11-the-internet-and-apis.md#s11-2).

**quotient**: The result of whole-number division with `//`. [Section 2.2](ch02-values-and-variables.md#s2-2).

## R

**RAG** (retrieval-augmented generation): Searching documents for the pieces that fit a question and giving them to the AI along with it. [Section 4.6](ch04-lists-and-loops.md#s4-6).

**rate limiting**: Limiting how many requests one user can make in a given time. [Section 21.3](ch21-from-here-to-production.md#s21-3).

**reasoning tokens**: Tokens a model spends thinking before it answers. They're billed as output. [Section 20.2](ch20-deploying-to-the-cloud.md#s20-2).

**reference answer**: A known-good answer that a judge compares another answer against. [Section 19.1](ch19-grading-comparing-and-staying-safe.md#s19-1).

**remainder**: What's left over after whole-number division, found with `%`. [Section 2.2](ch02-values-and-variables.md#s2-2).

**Render**: The cloud service the book uses to run the finished web service. [Section 20.5](ch20-deploying-to-the-cloud.md#s20-5).

**repository**: A folder whose history Git tracks. [Section 20.4](ch20-deploying-to-the-cloud.md#s20-4).

**request**: What one program sends to ask another for something. [Section 11.1](ch11-the-internet-and-apis.md#s11-1).

**response**: What the other program sends back. [Section 11.1](ch11-the-internet-and-apis.md#s11-1).

**return value**: The value a function hands back when it finishes. [Section 6.2](ch06-functions.md#s6-2).

## S

**SDK** (software development kit): A library that wraps an API to make it easier to use. [Section 11.6](ch11-the-internet-and-apis.md#s11-6).

**server**: A program that waits for requests and answers them. [Section 1.7](ch01-running-ai-on-your-computer.md#s1-7).

**session ID**: A name tag that tells the server which visitor a request comes from. [Section 16.3](ch16-turning-your-ai-into-an-api.md#s16-3).

**set**: A collection that holds each value only once. [Section 5.4](ch05-dictionaries-and-data-structures.md#s5-4).

**slicing**: Taking part of a list by giving a start and an end, like `shelf[0:2]`. [Section 4.1](ch04-lists-and-loops.md#s4-1).

**snake case**: A naming style with lowercase words joined by underscores. [Section 2.3](ch02-values-and-variables.md#s2-3).

**source**: The title of the part of the guide an answer came from. [Section 15.4](ch15-embeddings-and-rag.md#s15-4).

**SQL**: The language for asking a database for data. [Section 21.2](ch21-from-here-to-production.md#s21-2).

**SQLite**: A small database that lives in a single file. [Section 21.2](ch21-from-here-to-production.md#s21-2).

**standard library**: The modules that come with Python. [Section 8.3](ch08-errors-and-modules.md#s8-3).

**status code**: The number a server sends back to say how a request went, such as 200 or 404. [Section 11.2](ch11-the-internet-and-apis.md#s11-2).

**stream**: What `stream=True` gives you, which passes along each piece of an answer as soon as it's ready. [Section 13.5](ch13-prompts-and-conversations.md#s13-5).

**streaming**: Receiving an answer piece by piece instead of all at once. [Section 13.5](ch13-prompts-and-conversations.md#s13-5).

**string**: Text inside quotation marks. [Section 2.2](ch02-values-and-variables.md#s2-2).

**structured output**: An answer that comes back in a set shape. [Section 14.1](ch14-structured-output.md#s14-1).

**system prompt**: Directions that tell the AI how to behave, separate from the question. [Section 6.6](ch06-functions.md#s6-6).

## T

**task prefix**: A short label a model's card says to put in front of the text you embed. [Section 15.2](ch15-embeddings-and-rag.md#s15-2).

**temperature**: The setting that controls how bold the model is when it picks the next token. [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6).

**terminal**: A window where you control your computer by typing commands. [Section 1.3](ch01-running-ai-on-your-computer.md#s1-3).

**test**: Code that records "doing this should give this result." [Section 18.1](ch18-testing-and-evaluating.md#s18-1).

**thinking mode**: A mode where the model writes out a long plan before it answers. [Section 1.4](ch01-running-ai-on-your-computer.md#s1-4).

**tokens**: The pieces a model reads and writes text in. [Section 9.5](ch09-classes.md#s9-5).

**top_p**: A setting that limits the model's choice of next token in a different way than `temperature`. [Section 12.6](ch12-openai-compatible-api-basics.md#s12-6).

**traceback**: The long error message Python prints, showing the path the program took to the error. [Section 8.1](ch08-errors-and-modules.md#s8-1).

**tuple**: Like a list, but its values can't be changed after it's made. [Section 5.4](ch05-dictionaries-and-data-structures.md#s5-4).

**type**: The kind of a value, such as `int` or `str`. [Section 2.2](ch02-values-and-variables.md#s2-2).

**type hint**: A note in the code about which type a value should be. [Section 6.5](ch06-functions.md#s6-5).

## U

**unpacking**: Taking the values out of a tuple or list into separate variables in one step. [Section 5.4](ch05-dictionaries-and-data-structures.md#s5-4).

**URL**: The address of something on the internet. [Section 11.2](ch11-the-internet-and-apis.md#s11-2).

**UTF-8**: The standard encoding that can handle almost every letter in the world, plus emoji. [Section 7.3](ch07-strings-and-files.md#s7-3).

## V

**values**: The data stored under each key in a dictionary. [Section 5.1](ch05-dictionaries-and-data-structures.md#s5-1).

**variable**: A value with a name. [Section 2.3](ch02-values-and-variables.md#s2-3).

**vector**: A list of numbers. [Section 15.2](ch15-embeddings-and-rag.md#s15-2).

**vector database**: A database that stores vectors and quickly finds the ones that are close. [Section 21.2](ch21-from-here-to-production.md#s21-2).

**vector store**: Something that keeps chunks and their vectors together and searches them for you. [Section 15.5](ch15-embeddings-and-rag.md#s15-5).

**virtual environment**: A private copy of Python and its libraries for one project. [Section 10.3](ch10-from-notebook-to-project.md#s10-3).

## W

**web API**: An API where you ask a program across the internet to do something over HTTP. [Section 11.1](ch11-the-internet-and-apis.md#s11-1).

**while loop**: A loop that keeps going as long as its condition is `True`. [Section 4.4](ch04-lists-and-loops.md#s4-4).

**working directory**: The folder a program or terminal is working in right now. [Section 10.2](ch10-from-notebook-to-project.md#s10-2).
