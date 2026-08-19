from pathlib import Path
from typing import Dict, List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

# Determinar raíz del proyecto
BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BASE_DIR.parent


class Settings(BaseSettings):
    PROJECT_NAME: str = "CodeSentinel - AI Code Review & Live Docs"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Base de Datos (SQLite por defecto para facilidad local, conmutable a PostgreSQL)
    DATABASE_URL: str = Field(
        default=f"sqlite:///{BASE_DIR / 'codesentinel.db'}",
        description="URL de conexión SQLAlchemy para base de datos"
    )

    # Proveedor LLM preferido: "auto", "google", "openai"
    LLM_PROVIDER: str = Field(default="auto", description="Proveedor LLM: auto, google o openai")

    # Configuración Google AI Studio / Gemini
    GOOGLE_API_KEY: Optional[str] = Field(default=None, description="API Key de Google AI Studio / Gemini")
    GEMINI_API_KEY: Optional[str] = Field(default=None, description="Alias para API Key de Gemini")
    GOOGLE_MODEL: str = Field(default="gemini-1.5-flash", description="Modelo Google Gemini para evaluación y chat")

    # Configuración OpenAI
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="API Key de OpenAI")
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", description="Modelo OpenAI para evaluación")
    EMBEDDING_MODEL: str = Field(default="text-embedding-3-large", description="Modelo de embeddings RAG")

    # Rutas del Sistema
    KNOWLEDGE_BASE_PATH: Path = PROJECT_ROOT / "knowledge-base"
    CLONE_STORAGE_PATH: Path = BASE_DIR / "temp_repos"

    # Ponderaciones de los Criterios para el Score Global de Salud (Suma = 1.00)
    CRITERIA_WEIGHTS: Dict[str, float] = {
        "maintainability_index": 0.15,
        "cyclomatic_complexity": 0.15,
        "solid_principles": 0.15,
        "code_duplication": 0.10,
        "test_coverage": 0.15,
        "architecture": 0.15,
        "clean_code": 0.05,
        "dependency_version_control": 0.10,
    }

    # Umbrales Críticos de Alerta
    CRITICAL_SCORE_THRESHOLD: float = 60.0
    HIGH_COMPLEXITY_THRESHOLD: int = 15
    LOW_MAINTAINABILITY_THRESHOLD: float = 50.0

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "*"
    ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow"
    )


settings = Settings()
