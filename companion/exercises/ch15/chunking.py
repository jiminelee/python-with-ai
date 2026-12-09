"""Split the library guide into small, labeled pieces."""

from pathlib import Path


MAX_WORDS = 200


def split_words(text: str, max_words: int = MAX_WORDS) -> list[str]:
    words = text.split()
    pieces = []
    for start in range(0, len(words), max_words):
        pieces.append(" ".join(words[start:start + max_words]))
    return pieces


def load_chunks(folder: str) -> list[dict]:
    chunks = []
    for path in sorted(Path(folder).glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        title = paragraphs[0]
        for paragraph in paragraphs[1:]:
            for piece in split_words(paragraph):
                chunks.append({"source": title, "text": piece})
    return chunks


if __name__ == "__main__":
    chunks = load_chunks("data/guide")
    print(len(chunks), "chunks")
    for chunk in chunks[:3]:
        print(f"[{chunk['source']}] {chunk['text']}")
    longest = max([len(chunk["text"].split()) for chunk in chunks])
    print("Longest chunk:", longest, "words")
    print(len(split_words("word " * 450)), "pieces from 450 words")
