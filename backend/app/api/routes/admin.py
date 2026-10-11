from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import write_audit
from app.db import get_db
from app.dependencies import require_system_admin
from app.models import AuditEvent, User
from app.schemas import UserCreate, UserRead
from app.security import hash_password

router = APIRouter()


@router.get("/users", response_model=list[UserRead])
async def list_users(
    _: User = Depends(require_system_admin),
    db: AsyncSession = Depends(get_db),
) -> list[User]:
    return list((await db.scalars(select(User).order_by(User.created_at.desc()))).all())


@router.post("/users", response_model=UserRead)
async def create_user(
    payload: UserCreate,
    current_admin: User = Depends(require_system_admin),
    db: AsyncSession = Depends(get_db),
) -> User:
    email = payload.email.lower()
    if await db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email already exists")
    user = User(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    await db.flush()
    await write_audit(
        db,
        event_type="user.created",
        actor_user_id=current_admin.id,
        entity_type="user",
        entity_id=str(user.id),
    )
    await db.commit()
    await db.refresh(user)
    return user


@router.get("/audit")
async def list_audit_events(
    _: User = Depends(require_system_admin),
    db: AsyncSession = Depends(get_db),
    limit: int = 100,
):
    limit = max(1, min(limit, 500))
    rows = (
        await db.scalars(select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(limit))
    ).all()
    return [
        {
            "id": str(row.id),
            "project_id": str(row.project_id) if row.project_id else None,
            "actor_user_id": str(row.actor_user_id) if row.actor_user_id else None,
            "event_type": row.event_type,
            "entity_type": row.entity_type,
            "entity_id": row.entity_id,
            "details": row.details,
            "created_at": row.created_at,
        }
        for row in rows
    ]
