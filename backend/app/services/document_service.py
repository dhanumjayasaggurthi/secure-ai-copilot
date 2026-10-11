from __future__ import annotations

import hashlib
import uuid

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Chunk, Document, DocumentAccessScope
from app.services.ingestion import chunk_text
from app.services.providers import ModelProvider


async def create_indexed_document(
    db: AsyncSession,
    *,
    project_id: uuid.UUID,
    uploaded_by: uuid.UUID,
    title: str,
    source_type: str,
    source_uri: str | None,
    text: str,
    access_scope: DocumentAccessScope,
    content_sha256: str | None = None,
    metadata: dict | None = None,
) -> Document:
    document = Document(
        project_id=project_id,
        uploaded_by=uploaded_by,
        title=title,
        source_type=source_type,
        source_uri=source_uri,
        access_scope=access_scope,
        content_sha256=content_sha256 or hashlib.sha256(text.encode()).hexdigest(),
        metadata_json=metadata or {},
    )
    db.add(document)
    await db.flush()

    chunks = chunk_text(text)
    provider = ModelProvider()
    vectors = await provider.embed(chunks)
    for index, (content, vector) in enumerate(zip(chunks, vectors, strict=True)):
        db.add(
            Chunk(
                document_id=document.id,
                chunk_index=index,
                content=content,
                token_estimate=max(1, len(content) // 4),
                embedding=vector,
                metadata_json={},
            )
        )
    return document


async def delete_document(db: AsyncSession, document: Document) -> None:
    await db.execute(delete(Document).where(Document.id == document.id))
