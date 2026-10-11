import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import write_audit
from app.db import get_db
from app.dependencies import get_current_user, require_project_membership
from app.models import DocumentAccessScope, User
from app.services.document_service import create_indexed_document
from app.services.github_service import GitHubClient, GitHubImportError

router = APIRouter()


class GitHubFileImport(BaseModel):
    project_id: uuid.UUID
    owner: str = Field(min_length=1, max_length=100)
    repo: str = Field(min_length=1, max_length=100)
    path: str = Field(min_length=1, max_length=1000)
    ref: str = "main"
    access_scope: DocumentAccessScope = DocumentAccessScope.PROJECT


class GitHubIssueImport(BaseModel):
    project_id: uuid.UUID
    owner: str
    repo: str
    number: int = Field(gt=0)
    access_scope: DocumentAccessScope = DocumentAccessScope.PROJECT


@router.post("/file")
async def import_file(
    payload: GitHubFileImport,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await require_project_membership(payload.project_id, current_user, db)
    client = GitHubClient()
    try:
        text, source_uri = await client.fetch_file(payload.owner, payload.repo, payload.path, payload.ref)
    except GitHubImportError as exc:
        raise HTTPException(502, str(exc)) from exc
    document = await create_indexed_document(
        db,
        project_id=payload.project_id,
        uploaded_by=current_user.id,
        title=f"{payload.owner}/{payload.repo}:{payload.path}",
        source_type="github_file",
        source_uri=source_uri,
        text=text,
        access_scope=payload.access_scope,
    )
    await write_audit(db, event_type="github.file_imported", actor_user_id=current_user.id, project_id=payload.project_id, entity_type="document", entity_id=str(document.id))
    await db.commit()
    return {"document_id": str(document.id), "source_uri": source_uri}


@router.post("/issue")
async def import_issue(
    payload: GitHubIssueImport,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await require_project_membership(payload.project_id, current_user, db)
    client = GitHubClient()
    try:
        text, source_uri = await client.fetch_issue(payload.owner, payload.repo, payload.number)
    except GitHubImportError as exc:
        raise HTTPException(502, str(exc)) from exc
    document = await create_indexed_document(
        db,
        project_id=payload.project_id,
        uploaded_by=current_user.id,
        title=f"{payload.owner}/{payload.repo} issue #{payload.number}",
        source_type="github_issue",
        source_uri=source_uri,
        text=text,
        access_scope=payload.access_scope,
    )
    await write_audit(db, event_type="github.issue_imported", actor_user_id=current_user.id, project_id=payload.project_id, entity_type="document", entity_id=str(document.id))
    await db.commit()
    return {"document_id": str(document.id), "source_uri": source_uri}
