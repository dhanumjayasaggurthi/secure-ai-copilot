import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit import write_audit
from app.db import get_db
from app.dependencies import get_current_user, require_project_membership
from app.models import Project, ProjectMembership, Role, User
from app.schemas import MembershipCreate, MembershipRead, ProjectCreate, ProjectRead

router = APIRouter()


@router.get("", response_model=list[ProjectRead])
async def list_projects(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[Project]:
    if current_user.is_system_admin:
        return list((await db.scalars(select(Project).order_by(Project.created_at.desc()))).all())
    stmt = (
        select(Project)
        .join(ProjectMembership)
        .where(ProjectMembership.user_id == current_user.id)
        .order_by(Project.created_at.desc())
    )
    return list((await db.scalars(stmt)).all())


@router.post("", response_model=ProjectRead)
async def create_project(
    payload: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Project:
    project = Project(name=payload.name, description=payload.description, created_by=current_user.id)
    db.add(project)
    await db.flush()
    db.add(
        ProjectMembership(
            project_id=project.id,
            user_id=current_user.id,
            role=Role.PRODUCT_OWNER,
        )
    )
    await write_audit(
        db,
        event_type="project.created",
        actor_user_id=current_user.id,
        project_id=project.id,
        entity_type="project",
        entity_id=str(project.id),
    )
    await db.commit()
    await db.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectRead)
async def get_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Project:
    await require_project_membership(project_id, current_user, db)
    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "Project not found")
    return project


@router.post("/{project_id}/memberships", response_model=MembershipRead)
async def add_membership(
    project_id: uuid.UUID,
    payload: MembershipCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ProjectMembership:
    membership = await require_project_membership(project_id, current_user, db)
    if not current_user.is_system_admin and membership.role not in {
        Role.PRODUCT_OWNER,
        Role.ADMINISTRATOR,
    }:
        raise HTTPException(403, "Only Product Owner or Administrator can manage membership")
    if not await db.get(User, payload.user_id):
        raise HTTPException(404, "User not found")
    existing = await db.scalar(
        select(ProjectMembership).where(
            ProjectMembership.project_id == project_id,
            ProjectMembership.user_id == payload.user_id,
        )
    )
    if existing:
        existing.role = payload.role
        result = existing
    else:
        result = ProjectMembership(
            project_id=project_id, user_id=payload.user_id, role=payload.role
        )
        db.add(result)
    await write_audit(
        db,
        event_type="membership.upserted",
        actor_user_id=current_user.id,
        project_id=project_id,
        entity_type="user",
        entity_id=str(payload.user_id),
        details={"role": payload.role.value},
    )
    await db.commit()
    await db.refresh(result)
    return result
