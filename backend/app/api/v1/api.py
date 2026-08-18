from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    repos,
    analysis,
    metrics,
    architecture,
    chat,
    webhooks,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health & Diagnostics"])
api_router.include_router(repos.router, prefix="/repos", tags=["Repositories"])
api_router.include_router(analysis.router, prefix="/repos", tags=["Analysis & Streaming"])
api_router.include_router(metrics.router, prefix="/repos", tags=["Metrics & Findings"])
api_router.include_router(architecture.router, prefix="/repos", tags=["Architecture & ADRs"])
api_router.include_router(chat.router, prefix="/repos", tags=["Conversational RAG Chat"])
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["Git Webhooks & CI/CD"])
