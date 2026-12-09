"""Answers to Exercises 1 and 3 in Chapter 18. Run with: pytest"""

import settings
from fake_ai import FakeClient

settings.client = FakeClient()

from fastapi.testclient import TestClient

from main import app
from qa import sources_of

client = TestClient(app)


def test_sixth_file_is_turned_down() -> None:
    for number in range(5):
        files = {"file": (f"note{number}.txt", b"A note.", "text/plain")}
        response = client.post("/documents/casey", files=files)
        assert response.status_code == 200
    files = {"file": ("note5.txt", b"One too many.", "text/plain")}
    response = client.post("/documents/casey", files=files)
    assert response.status_code == 400
    assert response.json()["detail"] == "Too many documents."


def test_sources_have_no_repeats() -> None:
    hits = [
        (0.9, "Opening Hours", "Open Monday to Thursday..."),
        (0.8, "Opening Hours", "Closed on Sundays..."),
        (0.7, "Events", "Story Time..."),
    ]
    assert sources_of(hits) == ["Opening Hours", "Events"]
