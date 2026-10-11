from __future__ import annotations

import hashlib
import io
from dataclasses import dataclass

from docx import Document as DocxDocument
from pypdf import PdfReader


@dataclass(slots=True)
class ParsedDocument:
    text: str
    sha256: str
    metadata: dict


ALLOWED_TEXT_EXTENSIONS = {
    ".txt", ".md", ".py", ".ts", ".tsx", ".js", ".jsx", ".json", ".yaml", ".yml",
    ".toml", ".sql", ".html", ".css", ".java", ".cs", ".go", ".rs", ".xml"
}


def _normalize(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.replace("\r\n", "\n").split("\n")).strip()


def parse_bytes(filename: str, data: bytes) -> ParsedDocument:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        metadata = {"pages": len(reader.pages)}
    elif lower.endswith(".docx"):
        doc = DocxDocument(io.BytesIO(data))
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        metadata = {"paragraphs": len(doc.paragraphs)}
    elif any(lower.endswith(ext) for ext in ALLOWED_TEXT_EXTENSIONS):
        text = data.decode("utf-8", errors="strict")
        metadata = {}
    else:
        raise ValueError("Unsupported file type")

    normalized = _normalize(text)
    if not normalized:
        raise ValueError("Document contains no readable text")
    return ParsedDocument(
        text=normalized,
        sha256=hashlib.sha256(data).hexdigest(),
        metadata=metadata,
    )


def chunk_text(text: str, *, chunk_size: int = 1800, overlap: int = 250) -> list[str]:
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")
    text = _normalize(text)
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        if end < len(text):
            split = max(
                text.rfind("\n\n", start, end),
                text.rfind("\n", start, end),
                text.rfind(" ", start, end),
            )
            if split > start + chunk_size // 2:
                end = split
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
