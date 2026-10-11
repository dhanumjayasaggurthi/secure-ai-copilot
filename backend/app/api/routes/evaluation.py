import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user, require_project_membership
from app.models import EvaluationResult, User
from app.schemas import EvaluationCreate

router = APIRouter()


@router.post("")
async def create_evaluation(
    payload: EvaluationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    await require_project_membership(payload.project_id, current_user, db)
    result = EvaluationResult(
        project_id=payload.project_id,
        evaluator_user_id=current_user.id,
        case_name=payload.case_name,
        query_text=payload.query_text,
        expected_notes=payload.expected_notes,
        observed_answer=payload.observed_answer,
        retrieval_relevant=payload.retrieval_relevant,
        grounded=payload.grounded,
        citations_valid=payload.citations_valid,
        notes=payload.notes,
    )
    db.add(result)
    await db.commit()
    return {"id": str(result.id)}


@router.get("/{project_id}")
async def list_evaluations(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await require_project_membership(project_id, current_user, db)
    stmt = (
        select(EvaluationResult)
        .where(EvaluationResult.project_id == project_id)
        .order_by(EvaluationResult.created_at.desc())
    )
    rows = (await db.scalars(stmt)).all()
    return [
        {
            "id": str(row.id),
            "case_name": row.case_name,
            "retrieval_relevant": row.retrieval_relevant,
            "grounded": row.grounded,
            "citations_valid": row.citations_valid,
            "notes": row.notes,
            "created_at": row.created_at,
        }
        for row in rows
    ]
