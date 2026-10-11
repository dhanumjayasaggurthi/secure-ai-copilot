import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import AuditEvent


async def write_audit(
    db: AsyncSession,
    *,
    event_type: str,
    actor_user_id: uuid.UUID | None,
    project_id: uuid.UUID | None = None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    details: dict | None = None,
) -> None:
    db.add(
        AuditEvent(
            project_id=project_id,
            actor_user_id=actor_user_id,
            event_type=event_type,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details or {},
        )
    )
