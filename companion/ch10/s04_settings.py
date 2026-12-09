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
