from __future__ import annotations

import uuid
from dataclasses import dataclass

from sqlalchemy import and_, exists, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models import (
    Chunk,
    Document,
    DocumentAccessScope,
    DocumentPermission,
    ProjectMembership,
    Role,
    User,
)
from app.services.providers import ModelProvider


@dataclass(slots=True)
class RetrievedChunk:
    chunk: Chunk
    document: Document
    score: float


async def retrieve_authorized(
    db: AsyncSession,
    *,
    project_id: uuid.UUID,
    user: User,
    query: str,
    provider: ModelProvider,
) -> list[RetrievedChunk]:
    settings = get_settings()
    [query_vector] = await provider.embed([query])

    membership = await db.scalar(
        select(ProjectMembership).where(
            ProjectMembership.project_id == project_id,
            ProjectMembership.user_id == user.id,
        )
    )
    if not membership and not user.is_system_admin:
        return []

    role = Role.ADMINISTRATOR if user.is_system_admin else membership.role

    permission_exists = exists(
        select(DocumentPermission.id).where(
            DocumentPermission.document_id == Document.id,
            or_(
                DocumentPermission.user_id == user.id,
                DocumentPermission.role == role,
            ),
        )
    )

    allowed = or_(
        Document.access_scope == DocumentAccessScope.PROJECT,
        Document.uploaded_by == user.id,
        permission_exists,
    )
    if user.is_system_admin or role == Role.ADMINISTRATOR:
        allowed = Document.id.is_not(None)

    distance = Chunk.embedding.cosine_distance(query_vector)
    stmt = (
        select(Chunk, Document, distance.label("distance"))
        .join(Document, Document.id == Chunk.document_id)
        .where(and_(Document.project_id == project_id, allowed))
        .order_by(distance.asc())
        .limit(settings.rag_top_k)
    )
    rows = (await db.execute(stmt)).all()
    return [
        RetrievedChunk(chunk=row[0], document=row[1], score=max(0.0, 1.0 - float(row[2])))
        for row in rows
    ]


def build_context(items: list[RetrievedChunk]) -> tuple[str, list[dict]]:
    settings = get_settings()
    blocks: list[str] = []
    citations: list[dict] = []
    used = 0
    for number, item in enumerate(items, start=1):
        label = f"[{number}] {item.document.title}"
        if item.document.source_uri:
            label += f" ({item.document.source_uri})"
        block = f"{label}\n{item.chunk.content}"
        if used + len(block) > settings.rag_max_context_chars:
            break
        blocks.append(block)
        used += len(block)
        citations.append(
            {
                "document_id": item.document.id,
                "title": item.document.title,
                "source_uri": item.document.source_uri,
                "chunk_index": item.chunk.chunk_index,
                "excerpt": item.chunk.content[:400],
            }
        )
    return "\n\n".join(blocks), citations
