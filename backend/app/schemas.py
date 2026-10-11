import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import DocumentAccessScope, FeedbackRating, Role


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=12, max_length=128)


class UserRead(ORMModel):
    id: uuid.UUID
    email: EmailStr
    full_name: str
    is_active: bool
    is_system_admin: bool
    created_at: datetime


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)


class ProjectRead(ORMModel):
    id: uuid.UUID
    name: str
    description: str
    created_by: uuid.UUID
    created_at: datetime


class MembershipCreate(BaseModel):
    user_id: uuid.UUID
    role: Role


class MembershipRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    user_id: uuid.UUID
    role: Role


class DocumentRead(ORMModel):
    id: uuid.UUID
    project_id: uuid.UUID
    title: str
    source_type: str
    source_uri: str | None
    access_scope: DocumentAccessScope
    uploaded_by: uuid.UUID
    created_at: datetime


class PermissionGrant(BaseModel):
    user_id: uuid.UUID | None = None
    role: Role | None = None


class Citation(BaseModel):
    document_id: uuid.UUID
    title: str
    source_uri: str | None = None
    chunk_index: int
    excerpt: str


class QueryRequest(BaseModel):
    project_id: uuid.UUID
    question: str = Field(min_length=2, max_length=5000)


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]


class WorkflowRequest(BaseModel):
    project_id: uuid.UUID
    input_text: str = Field(min_length=2, max_length=12000)


class FeedbackCreate(BaseModel):
    project_id: uuid.UUID
    query_text: str
    answer_text: str
    rating: FeedbackRating
    comment: str | None = None
    citations: list[Citation] = []


class EvaluationCreate(BaseModel):
    project_id: uuid.UUID
    case_name: str = Field(min_length=1, max_length=200)
    query_text: str
    expected_notes: str = ""
    observed_answer: str
    retrieval_relevant: bool
    grounded: bool
    citations_valid: bool
    notes: str = ""
