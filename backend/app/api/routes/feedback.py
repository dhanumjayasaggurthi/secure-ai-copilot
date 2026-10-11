from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user, require_project_membership
from app.models import Feedback, User
from app.schemas import FeedbackCreate

router = APIRouter()


@router.post("")
async def create_feedback(
    payload: FeedbackCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    await require_project_membership(payload.project_id, current_user, db)
    feedback = Feedback(
        project_id=payload.project_id,
        user_id=current_user.id,
        query_text=payload.query_text,
        answer_text=payload.answer_text,
        rating=payload.rating,
        comment=payload.comment,
        citations_json=[c.model_dump(mode="json") for c in payload.citations],
    )
    db.add(feedback)
    await db.commit()
    return {"id": str(feedback.id)}
