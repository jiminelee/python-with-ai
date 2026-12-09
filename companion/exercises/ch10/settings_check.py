"""Exercise 1: tell the user which settings are missing."""

import os

from dotenv import load_dotenv

REQUIRED = ["AI_BASE_URL", "AI_MODEL", "AI_API_KEY"]


def missing_settings() -> list[str]:
    load_dotenv()
    return [name for name in REQUIRED if not os.environ.get(name)]


if __name__ == "__main__":
    missing = missing_settings()
    if missing:
        print("Missing settings:", ", ".join(missing))
        print("Copy .env.example to .env and fill them in.")
    else:
        print("All settings are ready.")
