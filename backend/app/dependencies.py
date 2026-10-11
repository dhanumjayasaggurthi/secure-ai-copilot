import uuid

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.db import get_db
from app.models import ProjectMembership, Role, User
from app.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{get_settings().api_prefix}/auth/token")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = uuid.UUID(decode_access_token(token))
    except (ValueError, jwt.PyJWTError):
        raise credentials_error from None

    user = await db.scalar(select(User).where(User.id == user_id))
    if not user or not user.is_active:
        raise credentials_error
    return user


async def require_project_membership(
    project_id: uuid.UUID,
    current_user: User,
    db: AsyncSession,
) -> ProjectMembership:
    membership = await db.scalar(
        select(ProjectMembership).where(
            ProjectMembership.project_id == project_id,
            ProjectMembership.user_id == current_user.id,
        )
    )
    if not membership and not current_user.is_system_admin:
        raise HTTPException(status_code=403, detail="Project access denied")
    if membership:
        return membership
    return ProjectMembership(
        project_id=project_id,
        user_id=current_user.id,
        role=Role.ADMINISTRATOR,
    )


def require_roles(*allowed: Role):
    async def dependency(
        project_id: uuid.UUID,
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db),
    ) -> ProjectMembership:
        membership = await require_project_membership(project_id, current_user, db)
        if current_user.is_system_admin or membership.role == Role.ADMINISTRATOR:
            return membership
        if membership.role not in allowed:
            raise HTTPException(status_code=403, detail="Insufficient project role")
        return membership

    return dependency


def require_system_admin(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_system_admin:
        raise HTTPException(status_code=403, detail="System administrator access required")
    return current_user
