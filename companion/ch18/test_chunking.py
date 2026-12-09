"""Tests for chunking.py. Run them with: pytest"""

from chunking import chunk_text, split_words


def test_one_chunk_per_paragraph() -> None:
    chunks = chunk_text("notes", "Water the fern.\n\nFeed the cat.")
    assert len(chunks) == 2
    assert chunks[1]["text"] == "Feed the cat."


def test_every_chunk_keeps_its_source() -> None:
    chunks = chunk_text("notes", "One.\n\nTwo.\n\nThree.")
    for chunk in chunks:
        assert chunk["source"] == "notes"


def test_empty_text_gives_no_chunks() -> None:
    assert chunk_text("notes", "") == []


def test_long_paragraph_is_split() -> None:
    text = "word " * 450
    pieces = split_words(text, max_words=200)
    assert len(pieces) == 3
    assert len(pieces[0].split()) == 200
