from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.entities import Repo, AnalysisRun, Metric, Finding
from app.schemas.api import ChatRequest, ChatResponse
from app.rag.retriever import get_knowledge_retriever
from app.core.llm import get_llm

router = APIRouter()


@router.post("/{repo_id}/chat", response_model=ChatResponse, summary="Chat conversacional RAG sobre el repositorio")
def chat_with_repo(
    repo_id: str,
    req: ChatRequest,
    db: Session = Depends(get_db),
):
    """
    Permite al desarrollador hacer preguntas sobre el estado, métricas y rúbricas aplicadas al repositorio.
    Combina el contexto de las métricas del repo con la recuperación semántica de la base de conocimiento (RAG)
    y el motor LLM configurado (Google Gemini / OpenAI).
    """
    repo = db.query(Repo).filter_by(id=repo_id).first()
    if not repo:
        raise HTTPException(status_code=404, detail="Repositorio no encontrado")

    # 1. Obtener última corrida del repositorio
    last_run = (
        db.query(AnalysisRun)
        .filter_by(repo_id=repo_id)
        .order_by(AnalysisRun.started_at.desc())
        .first()
    )

    metrics_summary = "Sin análisis previos."
    findings_summary = "Sin hallazgos."
    if last_run:
        metrics = db.query(Metric).filter_by(run_id=last_run.id).all()
        metrics_summary = ", ".join([f"{m.criterio}: {m.valor}" for m in metrics])
        
        findings = db.query(Finding).filter_by(run_id=last_run.id).limit(5).all()
        findings_summary = "; ".join([f"{f.criterio} en {f.file_path}: {f.explicacion}" for f in findings])

    # 2. Recuperar contexto RAG de la Base de Conocimiento
    retriever = get_knowledge_retriever()
    rag_chunks = retriever.search_general(req.message, top_k=3)

    cited_sources = [c.get("doc_path", "criterio") for c in rag_chunks]
    rag_context_text = "\n".join([f"- **{c.get('heading', '')}**: {c.get('content', '')[:250]}..." for c in rag_chunks])

    # 3. Generar respuesta con el motor LLM (Google Gemini / OpenAI) si está disponible
    llm = get_llm(temperature=0.3)
    if llm:
        system_prompt = (
            f"Eres CodeSentinel AI, un arquitecto de software y auditor senior de calidad de código.\n"
            f"Estás asistiendo al equipo en el repositorio '{repo.name}'.\n"
            f"Score Global actual: {last_run.global_score if last_run else 'N/A'}/100\n"
            f"Métricas registradas: {metrics_summary}\n"
            f"Hallazgos recientes: {findings_summary}\n\n"
            f"Base de conocimiento técnica y Rúbricas RAG recuperadas:\n{rag_context_text}\n\n"
            f"Instrucciones:\n"
            f"- Responde a la consulta del desarrollador en español, de forma precisa, técnica y profesional.\n"
            f"- Cita las reglas de arquitectura, SOLID o Clean Code correspondientes.\n"
            f"- Ofrece ejemplos de código y sugerencias de refactorización cuando sea pertinente."
        )
        try:
            ai_msg = llm.invoke([
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": req.message}
            ])
            response_text = ai_msg.content if hasattr(ai_msg, "content") else str(ai_msg)
            return ChatResponse(
                response=response_text,
                cited_sources=list(set(cited_sources)),
            )
        except Exception as e:
            # Fallback en caso de error de red o cuota del LLM
            pass

    # 4. Respuesta estructurada de contingencia (Deterministic Engine)
    response_text = (
        f"**Análisis de CodeSentinel para el repositorio '{repo.name}':**\n\n"
        f"Score Global de Salud: **{last_run.global_score if last_run else 'N/A'}/100**.\n\n"
        f"**Métricas registradas:** {metrics_summary}\n\n"
        f"**Rúbricas y Criterios Técnicos RAG:**\n{rag_context_text}\n\n"
        f"**Recomendación:** Aplica las sugerencias de desacoplamiento y modularidad registradas en el panel de hallazgos."
    )

    return ChatResponse(
        response=response_text,
        cited_sources=list(set(cited_sources)),
    )
