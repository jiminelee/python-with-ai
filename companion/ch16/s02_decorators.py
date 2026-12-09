"""Reading decorators: run this file to see what @ does."""

def shout(text: str) -> str:
    return text.upper() + "!"


say = shout
print(say("quiet please"))
print(type(shout))


def apply_to_titles(titles: list[str], change) -> list:
    return [change(title) for title in titles]


print(apply_to_titles(["dune", "matilda"], shout))
print(apply_to_titles(["dune", "matilda"], len))


import time
from functools import cache


@cache
def slow_lookup(title: str) -> str:
    time.sleep(2)  # pretend this asks a slow server
    return f"{title}: shelf 7"


start = time.time()
print(slow_lookup("Dune"))
print(f"{time.time() - start:.1f}s")

start = time.time()
print(slow_lookup("Dune"))
print(f"{time.time() - start:.1f}s")


def timed(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        print(f"({func.__name__} took {time.time() - start:.1f}s)")
        return result

    return wrapper


@timed
def find_shelf(title: str) -> str:
    time.sleep(1)  # pretend this asks a slow server
    return f"{title}: shelf 7"


print(find_shelf("Matilda"))
