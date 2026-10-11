import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import exists, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import write_audit
from app.config import get_settings
from app.db import get_db
from app.dependencies import get_current_user, require_project_membership
from app.models import (
    Document,
    DocumentAccessScope,
    DocumentPermission,
    Role,
    User,
)
from app.schemas import DocumentRead, PermissionGrant
from app.services.document_service import create_indexed_document
from app.services.ingestion import parse_bytes

router = APIRouter()


@router.get("/{project_id}", response_model=list[DocumentRead])
async def list_documents(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[Document]:
    membership = await require_project_membership(project_id, current_user, db)
    role = Role.ADMINISTRATOR if current_user.is_system_admin else membership.role
    if current_user.is_system_admin or role == Role.ADMINISTRATOR:
        allowed = Document.id.is_not(None)
    else:
        permission_exists = exists(
            select(DocumentPermission.id).where(
                DocumentPermission.document_id == Document.id,
                or_(
                    DocumentPermission.user_id == current_user.id,
                    DocumentPermission.role == role,
                ),
            )
        )
        allowed = or_(
            Document.access_scope == DocumentAccessScope.PROJECT,
            Document.uploaded_by == current_user.id,
            permission_exists,
        )
    stmt = (
        select(Document)
        .where(Document.project_id == project_id, allowed)
        .order_by(Document.created_at.desc())
    )
    return list((await db.scalars(stmt)).all())


@router.post("/{project_id}", response_model=DocumentRead)
async def upload_document(
    project_id: uuid.UUID,
    file: UploadFile = File(...),
    access_scope: DocumentAccessScope = Form(DocumentAccessScope.PROJECT),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Document:
    await require_project_membership(project_id, current_user, db)
    data = await file.read(get_settings().max_upload_bytes + 1)
    if len(data) > get_settings().max_upload_bytes:
        raise HTTPException(413, "File exceeds upload size limit")
    try:
        parsed = parse_bytes(file.filename or "upload.txt", data)
        document = await create_indexed_document(
            db,
            project_id=project_id,
            uploaded_by=current_user.id,
            title=file.filename or "Untitled",
            source_type="upload",
            source_uri=None,
            text=parsed.text,
            access_scope=access_scope,
            content_sha256=parsed.sha256,
            metadata=parsed.metadata,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    await write_audit(
        db,
        event_type="document.ingested",
        actor_user_id=current_user.id,
        project_id=project_id,
        entity_type="document",
        entity_id=str(document.id),
    )
    await db.commit()
    await db.refresh(document)
    return document


@router.post("/{project_id}/{document_id}/permissions")
async def grant_permission(
    project_id: uuid.UUID,
    document_id: uuid.UUID,
    payload: PermissionGrant,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    membership = await require_project_membership(project_id, current_user, db)
    if (
        not current_user.is_system_admin
        and membership.role not in {Role.PRODUCT_OWNER, Role.ADMINISTRATOR}
    ):
        raise HTTPException(403, "Only Product Owner or Administrator can manage permissions")
    document = await db.get(Document, document_id)
    if not document or document.project_id != project_id:
        raise HTTPException(404, "Document not found")
    if bool(payload.user_id) == bool(payload.role):
        raise HTTPException(400, "Provide exactly one of user_id or role")
    db.add(
        DocumentPermission(
            document_id=document_id,
            user_id=payload.user_id,
            role=payload.role,
        )
    )
    await write_audit(
        db,
        event_type="document.permission_granted",
        actor_user_id=current_user.id,
        project_id=project_id,
        entity_type="document",
        entity_id=str(document_id),
        details={
            "user_id": str(payload.user_id) if payload.user_id else None,
            "role": payload.role.value if payload.role else None,
        },
    )
    await db.commit()
    return {"status": "created"}
