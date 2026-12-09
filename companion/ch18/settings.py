"""Read the four settings from .env (Chapter 15)."""

import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

AI_BASE_URL = os.environ["AI_BASE_URL"]
AI_MODEL = os.environ["AI_MODEL"]
AI_EMBED_MODEL = os.environ["AI_EMBED_MODEL"]
AI_API_KEY = os.environ["AI_API_KEY"]

client = OpenAI(base_url=AI_BASE_URL, api_key=AI_API_KEY)
