from fastapi import APIRouter

from app.api.routes import admin, auth, documents, evaluation, feedback, github, health, projects, query

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(query.router, prefix="/query", tags=["query"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
api_router.include_router(evaluation.router, prefix="/evaluation", tags=["evaluation"])
api_router.include_router(github.router, prefix="/github", tags=["github"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
