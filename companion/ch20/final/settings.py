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
