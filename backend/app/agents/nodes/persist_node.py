from datetime import datetime
from typing import Dict, Any
from app.schemas.state import AnalysisState
from app.core.database import SessionLocal
from app.models.entities import (
    AnalysisRun,
    Metric,
    Finding,
    ArchitectureDiff,
    GeneratedDoc,
    RunStatus,
)
from app.analyzers.repo_cloner import RepoCloner


def persist_node(state: AnalysisState) -> Dict[str, Any]:
    """Nodo 6: Persiste los resultados del análisis en la base de datos relacional."""
    run_id = state.get("run_id")
    repo_id = state.get("repo_id")
    eval_report = state.get("evaluation_report", {})
    solid_violations = state.get("solid_violations", [])
    arch_diff = state.get("architecture_diff", {})
    generated_docs = state.get("generated_docs", [])
    errors = state.get("errors", [])

    if not run_id:
        return {"current_step": "completed"}

    db = SessionLocal()
    try:
        # 1. Actualizar AnalysisRun
        run = db.query(AnalysisRun).filter_by(id=run_id).first()
        if run:
            if errors:
                run.status = RunStatus.FAILED.value
                run.error_message = "\n".join(errors)
            else:
                run.status = RunStatus.COMPLETED.value
                run.global_score = eval_report.get("global_score")
            run.finished_at = datetime.utcnow()
            db.add(run)

        # 2. Persistir Métricas de Criterios
        criterion_scores = eval_report.get("criterion_scores", {})
        deps_data = state.get("dependencies", {})
        for crit_name, score_val in criterion_scores.items():
            metric_details = deps_data if crit_name == "dependency_version_control" else None
            metric = Metric(
                run_id=run_id,
                criterio=crit_name,
                valor=float(score_val),
                umbral_config=70.0,
                severidad="info" if score_val >= 60 else "warning",
                detalles=metric_details,
            )
            db.add(metric)

        # 3. Persistir Hallazgos (Findings)
        for f in solid_violations:
            finding = Finding(
                run_id=run_id,
                file_path=f.get("file", "unknown"),
                function_name=f.get("function"),
                line_number=f.get("line"),
                criterio=f.get("criterio", "general"),
                veredicto=f.get("veredicto", "advertencia"),
                explicacion=f.get("explicacion", ""),
                rag_source=f.get("fragmento_rag_citado"),
                severidad=f.get("severidad", "high"),
                sugerencia=f.get("sugerencia"),
            )
            db.add(finding)

        # 4. Persistir Diferencias Arquitectónicas
        if arch_diff:
            arch_record = ArchitectureDiff(
                run_id=run_id,
                resumen=f"Módulos analizados: {arch_diff.get('total_modules', 0)}. Ciclos: {len(arch_diff.get('circular_dependencies', []))}",
                dependencias_nuevas=[],
                dependencias_rotas=[],
                ciclos_detectados=arch_diff.get("circular_dependencies", []),
            )
            db.add(arch_record)

        # 5. Persistir Documentos Generados
        for doc in generated_docs:
            if repo_id:
                gen_doc = GeneratedDoc(
                    repo_id=repo_id,
                    tipo=doc.get("tipo", "adr"),
                    path=doc.get("path", ""),
                    titulo=doc.get("titulo", "Documento"),
                    contenido=doc.get("contenido", ""),
                )
                db.add(gen_doc)

        db.commit()
    except Exception as e:
        db.rollback()
        errors.append(f"Error al persistir en BD: {str(e)}")
    finally:
        db.close()

    # Limpieza de carpeta temporal si aplica
    local_path = state.get("local_path", "")
    if "temp_repos" in local_path:
        RepoCloner().cleanup(local_path)

    return {
        "current_step": "completed",
        "errors": errors,
    }
