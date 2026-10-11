import os

os.environ.setdefault("JWT_SECRET", "test-secret-value-that-is-more-than-32-characters")

from app.services.ingestion import chunk_text, parse_bytes


def test_text_parsing_and_hash():
    parsed = parse_bytes("requirements.md", b"# Requirement\nThe system shall authenticate users.")
    assert "authenticate users" in parsed.text
    assert len(parsed.sha256) == 64


def test_chunking_preserves_content():
    text = "A" * 2500 + "\n\n" + "B" * 2500
    chunks = chunk_text(text, chunk_size=1800, overlap=200)
    assert len(chunks) >= 3
    assert chunks[0].startswith("A")
    assert chunks[-1].endswith("B")
