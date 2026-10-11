from __future__ import annotations

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.services.providers import ModelProvider
from app.services.retrieval import build_context, retrieve_authorized

SYSTEM_PROMPT = """You are the project copilot for a software engineering project.
Use only the supplied project context for project-specific claims.
If the context does not support an answer, say that the available project material does not establish it.
Do not invent status, approvals, dates, metrics, implementation details, or completed work.
Use citation markers such as [1], [2] that correspond to the supplied context blocks.
Be concise and specific."""


async def answer_question(
    db: AsyncSession,
    *,
    project_id: uuid.UUID,
    user: User,
    question: str,
) -> tuple[str, list[dict]]:
    provider = ModelProvider()
    retrieved = await retrieve_authorized(
        db, project_id=project_id, user=user, query=question, provider=provider
    )
    context, citations = build_context(retrieved)
    if not context:
        return "No authorized project source was found for this question.", []

    prompt = f"""Project context:
{context}

Question:
{question}

Answer using only the project context above."""
    answer = await provider.chat(SYSTEM_PROMPT, prompt)
    return answer, citations


async def run_workflow(
    db: AsyncSession,
    *,
    project_id: uuid.UUID,
    user: User,
    input_text: str,
    instruction: str,
) -> tuple[str, list[dict]]:
    provider = ModelProvider()
    retrieved = await retrieve_authorized(
        db, project_id=project_id, user=user, query=input_text, provider=provider
    )
    context, citations = build_context(retrieved)
    prompt = f"""Project context:
{context or "No additional project context was retrieved."}

Input:
{input_text}

Task:
{instruction}

Use the supplied input and authorized project context only."""
    return await provider.chat(SYSTEM_PROMPT, prompt), citations
