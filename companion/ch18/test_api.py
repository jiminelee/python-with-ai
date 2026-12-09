"""Tests for the Library Q&A server, with a fake AI. Run with: pytest"""

import settings
from fake_ai import FakeClient

# Swap in the fake before the service is imported. ai.py takes the
# client from settings when it's imported, so the order matters.
settings.client = FakeClient()

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_empty_question_is_turned_down() -> None:
    response = client.post("/ask", json={"session_id": "sam", "question": ""})
    assert response.status_code == 422


def test_pdf_is_turned_down() -> None:
    files = {"file": ("notes.pdf", b"%PDF-1.4", "application/pdf")}
    response = client.post("/documents/sam", files=files)
    assert response.status_code == 400
    assert response.json()["detail"] == "Upload a .txt file."


def test_big_file_is_turned_down() -> None:
    files = {"file": ("big.txt", b"word " * 5_000, "text/plain")}
    response = client.post("/documents/sam", files=files)
    assert response.status_code == 413


def test_each_visitor_sees_only_their_files() -> None:
    files = {"file": ("plants.txt", b"Water the fern.", "text/plain")}
    client.post("/documents/robin", files=files)
    robin = client.get("/documents/robin").json()["documents"]
    alex = client.get("/documents/alex").json()["documents"]
    assert "plants" in robin
    assert "plants" not in alex


def test_ask_returns_the_answer_and_sources() -> None:
    question = {"session_id": "sam", "question": "Is there Wi-Fi?"}
    data = client.post("/ask", json=question).json()
    assert data["answer"] == "This is a fake answer."
    assert len(data["sources"]) > 0
