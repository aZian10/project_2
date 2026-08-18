from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, ConfigDict, Field


# Repositorios
class RepoCreate(BaseModel):
    url: str = Field(..., description="URL pública o accesible de Git (GitHub, GitLab, etc.)")
    name: Optional[str] = Field(None, description="Nombre descriptivo del repositorio")
    default_branch: str = Field("main", description="Rama por defecto a analizar")


class RepoResponse(BaseModel):
    id: str
    url: str
    name: str
    default_branch: str
    connected_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Análisis
class AnalysisCreateRequest(BaseModel):
    repo_url: str = Field(..., description="URL del repositorio Git")
    branch: Optional[str] = Field("main", description="Rama específica a analizar")


class AnalysisJobResponse(BaseModel):
    job_id: str
    repo_id: str
    status: str
    message: str


class MetricResponse(BaseModel):
    id: str
    criterio: str
    valor: float
    umbral_config: Optional[float] = None
    severidad: str
    detalles: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(from_attributes=True)


class FindingResponse(BaseModel):
    id: str
    file_path: str
    function_name: Optional[str] = None
    line_number: Optional[int] = None
    criterio: str
    veredicto: str
    explicacion: str
    rag_source: Optional[str] = None
    severidad: str
    sugerencia: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ArchitectureSummaryResponse(BaseModel):
    run_id: str
    resumen: str
    dependencias_nuevas: List[str] = []
    dependencias_rotas: List[str] = []
    ciclos_detectados: List[str] = []


class AnalysisRunDetailResponse(BaseModel):
    id: str
    repo_id: str
    commit_sha: Optional[str] = None
    branch: str
    triggered_by: str
    status: str
    global_score: Optional[float] = None
    error_message: Optional[str] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    metrics: List[MetricResponse] = []
    findings: List[FindingResponse] = []
    architecture_diff: Optional[ArchitectureSummaryResponse] = None

    model_config = ConfigDict(from_attributes=True)


# Chat RAG
class ChatRequest(BaseModel):
    message: str = Field(..., description="Pregunta del desarrollador sobre el repo o sus métricas")
    context_filters: Optional[Dict[str, Any]] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    response: str
    cited_sources: List[str] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)
