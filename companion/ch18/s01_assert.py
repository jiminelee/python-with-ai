"""Check chunk_text() with assert: say what should be true."""

from chunking import chunk_text

chunks = chunk_text("notes", "Water the fern.\n\nFeed the cat.")
assert len(chunks) == 2
assert chunks[0] == {"source": "notes", "text": "Water the fern."}
assert chunk_text("notes", "") == []
print("All checks passed.")
