"""Split text into small, labeled pieces (Chapter 15)."""

from pathlib import Path

MAX_WORDS = 200


def split_words(text: str, max_words: int = MAX_WORDS) -> list[str]:
    words = text.split()
    pieces = []
    for start in range(0, len(words), max_words):
        pieces.append(" ".join(words[start:start + max_words]))
    return pieces


def chunk_text(source: str, text: str) -> list[dict]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    chunks = []
    for paragraph in text.split("\n\n"):
        for piece in split_words(paragraph.strip()):
            chunks.append({"source": source, "text": piece})
    return chunks


def load_chunks(folder: str) -> list[dict]:
    chunks = []
    for path in sorted(Path(folder).glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        title, body = text.split("\n", 1)
        chunks += chunk_text(title.strip(), body)
    return chunks
