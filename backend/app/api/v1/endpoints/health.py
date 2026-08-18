from pathlib import Path
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db
from app.core.config import settings

router = APIRouter()


@router.get("/health", summary="Health Check & System Status")
def health_check(db: Session = Depends(get_db)):
    # 1. Probar conexión a Base de Datos
    db_status = "connected"
    try:
        db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"error: {str(e)}"

    # 2. Verificar existencia de la Base de Conocimiento
    kb_path = Path(settings.KNOWLEDGE_BASE_PATH)
    kb_criteria_count = 0
    kb_standards_count = 0
    if kb_path.exists():
        criteria_dir = kb_path / "criteria"
        if criteria_dir.exists():
            kb_criteria_count = len(list(criteria_dir.glob("*.md")))
        standards_dir = kb_path / "team-standards"
        if standards_dir.exists():
            kb_standards_count = len(list(standards_dir.glob("*.md")))

    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "database": db_status,
        "knowledge_base": {
            "path": str(kb_path),
            "criteria_documents": kb_criteria_count,
            "team_standards_documents": kb_standards_count,
        },
        "criteria_weights": settings.CRITERIA_WEIGHTS,
    }
