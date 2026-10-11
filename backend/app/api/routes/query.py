from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.dependencies import get_current_user, require_project_membership
from app.models import Role, User
from app.schemas import QueryRequest, QueryResponse, WorkflowRequest
from app.services.providers import ProviderError
from app.services.rag import answer_question, run_workflow

router = APIRouter()


async def _authorize(project_id, user, db, allowed_roles: set[Role] | None = None):
    membership = await require_project_membership(project_id, user, db)
    if (
        allowed_roles
        and not user.is_system_admin
        and membership.role != Role.ADMINISTRATOR
        and membership.role not in allowed_roles
    ):
        raise HTTPException(403, "This workflow is not available for the assigned project role")
    return membership


@router.post("", response_model=QueryResponse)
async def query_project(
    payload: QueryRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> QueryResponse:
    await _authorize(payload.project_id, current_user, db)
    try:
        answer, citations = await answer_question(
            db,
            project_id=payload.project_id,
            user=current_user,
            question=payload.question,
        )
    except ProviderError as exc:
        raise HTTPException(503, str(exc)) from exc
    return QueryResponse(answer=answer, citations=citations)


async def workflow(payload, instruction, current_user, db, allowed_roles):
    await _authorize(payload.project_id, current_user, db, allowed_roles)
    try:
        answer, citations = await run_workflow(
            db,
            project_id=payload.project_id,
            user=current_user,
            input_text=payload.input_text,
            instruction=instruction,
        )
    except ProviderError as exc:
        raise HTTPException(503, str(exc)) from exc
    return QueryResponse(answer=answer, citations=citations)


@router.post("/refine-story", response_model=QueryResponse)
async def refine_story(
    payload: WorkflowRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await workflow(
        payload,
        "Identify unclear or missing acceptance criteria and propose a concise refinement. "
        "Do not change the intended scope without stating the change.",
        current_user,
        db,
        {Role.PRODUCT_OWNER},
    )


@router.post("/sprint-summary", response_model=QueryResponse)
async def sprint_summary(
    payload: WorkflowRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await workflow(
        payload,
        "Summarize the sprint status using only supported project records. "
        "Separate completed, in-progress, blocked, and unknown items.",
        current_user,
        db,
        {Role.PRODUCT_OWNER, Role.SCRUM_MASTER},
    )


@router.post("/change-impact", response_model=QueryResponse)
async def change_impact(
    payload: WorkflowRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await workflow(
        payload,
        "Analyze change impact using the available requirements, design, issue, "
        "and source-code evidence. List affected areas and uncertainty.",
        current_user,
        db,
        {Role.DEVELOPER, Role.PRODUCT_OWNER},
    )


@router.post("/test-suggestions", response_model=QueryResponse)
async def test_suggestions(
    payload: WorkflowRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await workflow(
        payload,
        "Create test suggestions traceable to the supplied story and acceptance criteria. "
        "Include preconditions, steps, and expected results.",
        current_user,
        db,
        {Role.QA},
    )
