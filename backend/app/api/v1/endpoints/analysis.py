import asyncio
import json
import time
from typing import Dict, Any
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db, SessionLocal
from app.models.entities import Repo, AnalysisRun, TriggerType, RunStatus
from app.schemas.api import (
    AnalysisCreateRequest,
    AnalysisJobResponse,
    AnalysisRunDetailResponse,
)
from app.agents.graph import code_sentinel_graph

router = APIRouter()

# Almacén en memoria para eventos de progreso en tiempo real (SSE)
job_progress_events: Dict[str, list] = {}


def run_analysis_task(run_id: str, repo_id: str, repo_url: str, branch: str):
    """Tarea en segundo plano que ejecuta el grafo de LangGraph."""
    job_progress_events[run_id] = [
        {"step": "cloning", "progress": 15, "message": "Clonando repositorio...", "timestamp": time.time()}
    ]

    initial_state = {
        "run_id": run_id,
        "repo_id": repo_id,
        "repo_url": repo_url,
        "branch": branch,
        "local_path": "",
        "languages_detected": [],
        "files": [],
        "static_metrics": {},
        "complexity_findings": [],
        "solid_violations": [],
        "architecture_diff": None,
        "rag_context": [],
        "evaluation_report": {},
        "generated_docs": [],
        "errors": [],
        "retry_count": 0,
        "current_step": "init",
    }

    try:
        # Registrar eventos de progreso simulados durante el flujo
        job_progress_events[run_id].append({
            "step": "static_analysis",
            "progress": 40,
            "message": "Calculando AST, Complejidad Ciclomática y Duplicación...",
            "timestamp": time.time(),
        })

        # Invocar grafo de LangGraph
        result = code_sentinel_graph.invoke(initial_state)

        job_progress_events[run_id].append({
            "step": "rag_evaluation",
            "progress": 80,
            "message": "Evaluando principios SOLID, Clean Code y arquitectura con RAG...",
            "timestamp": time.time(),
        })

        job_progress_events[run_id].append({
            "step": "completed",
            "progress": 100,
            "message": "Análisis finalizado con éxito.",
            "global_score": result.get("evaluation_report", {}).get("global_score", 0.0),
            "timestamp": time.time(),
        })
    except Exception as e:
        job_progress_events[run_id].append({
            "step": "failed",
            "progress": 100,
            "message": f"Error en análisis: {str(e)}",
            "timestamp": time.time(),
        })
        # Actualizar estado a FAILED en BD
        db = SessionLocal()
        try:
            run = db.query(AnalysisRun).filter_by(id=run_id).first()
            if run:
                run.status = RunStatus.FAILED.value
                run.error_message = str(e)
                db.commit()
        finally:
            db.close()


@router.post("/analyze", response_model=AnalysisJobResponse, summary="Disparar análisis de repositorio")
def trigger_analysis(
    req: AnalysisCreateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Crea un job de análisis asíncrono y lo ejecuta en segundo plano con LangGraph."""
    # 1. Crear o recuperar Repo
    repo = db.query(Repo).filter_by(url=req.repo_url).first()
    if not repo:
        name = req.repo_url.split("/")[-1].replace(".git", "")
        repo = Repo(
            url=req.repo_url,
            name=name,
            default_branch=req.branch or "main",
        )
        db.add(repo)
        db.commit()
        db.refresh(repo)

    # 2. Crear AnalysisRun en estado PENDING
    run = AnalysisRun(
        repo_id=repo.id,
        branch=req.branch or "main",
        triggered_by=TriggerType.MANUAL.value,
        status=RunStatus.PENDING.value,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    # 3. Lanzar tarea en segundo plano
    background_tasks.add_task(
        run_analysis_task,
        run.id,
        repo.id,
        req.repo_url,
        req.branch or "main",
    )

    return AnalysisJobResponse(
        job_id=run.id,
        repo_id=repo.id,
        status=RunStatus.PENDING.value,
        message="Análisis encolado y en ejecución.",
    )


@router.get("/analyze/{job_id}/stream", summary="Streaming SSE en tiempo real del progreso de análisis")
async def stream_analysis_progress(job_id: str, db: Session = Depends(get_db)):
    """Transmite eventos SSE (Server-Sent Events) con el estado en vivo del pipeline de análisis."""
    async def event_generator():
        sent_indices = 0
        timeout = 60  # 60 segundos máx
        start_time = time.time()

        while time.time() - start_time < timeout:
            events = job_progress_events.get(job_id, [])
            while sent_indices < len(events):
                event_data = events[sent_indices]
                yield f"data: {json.dumps(event_data)}\n\n"
                sent_indices += 1

                if event_data.get("step") in ("completed", "failed"):
                    return

            # También verificar estado en base de datos si no hay eventos nuevos
            run = db.query(AnalysisRun).filter_by(id=job_id).first()
            if run and run.status == RunStatus.COMPLETED.value and sent_indices == 0:
                final_event = {
                    "step": "completed",
                    "progress": 100,
                    "message": "Análisis completado.",
                    "global_score": run.global_score,
                }
                yield f"data: {json.dumps(final_event)}\n\n"
                return

            await asyncio.sleep(0.8)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/runs/{run_id}", response_model=AnalysisRunDetailResponse, summary="Obtener detalle de una corrida")
def get_run_detail(run_id: str, db: Session = Depends(get_db)):
    run = db.query(AnalysisRun).filter_by(id=run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Corrida de análisis no encontrada")
    return run
