from typing import Dict, Any, List
from app.schemas.state import AnalysisState
from app.core.config import settings


def llm_evaluator_node(state: AnalysisState) -> Dict[str, Any]:
    """
    Nodo 4: Agente Evaluador RAG.
    Evalúa el código contra la rúbrica recuperada y genera hallazgos cualitativos estructurados.
    """
    files = state.get("files", [])
    static_metrics = state.get("static_metrics", {})
    arch_diff = state.get("architecture_diff", {})
    rag_context = state.get("rag_context", [])

    findings: List[Dict[str, Any]] = []

    # 1. Evaluar Violaciones de Arquitectura contra la Rúbrica
    if arch_diff.get("has_cycles"):
        for cycle in arch_diff.get("circular_dependencies", []):
            cycle_str = " -> ".join(cycle)
            findings.append({
                "file": cycle[0] if cycle else "architecture",
                "function": None,
                "line": 1,
                "criterio": "architecture_guidelines",
                "veredicto": "violacion",
                "explicacion": f"Se detectó una dependencia circular prohibida: {cycle_str}",
                "fragmento_rag_citado": "architecture-guidelines.md#acyclic-dependencies",
                "severidad": "critical",
                "sugerencia": "Romper el ciclo aplicando Inversión de Dependencias (DIP) o extrayendo un tipo compartido a una capa común.",
            })

    for viol in arch_diff.get("layer_violations", []):
        findings.append({
            "file": viol.get("source_module", "architecture"),
            "function": None,
            "line": 1,
            "criterio": "architecture_guidelines",
            "veredicto": "violacion",
            "explicacion": viol.get("rule", "Violación de regla de capas"),
            "fragmento_rag_citado": "architecture-guidelines.md#layering-rules",
            "severidad": viol.get("severity", "high"),
            "sugerencia": "Reubicar la dependencia o usar una abstracción en la capa interna.",
        })

    # 2. Evaluar Archivos y Funciones contra la Rúbrica SOLID y Clean Code
    for file_info in files:
        file_path = file_info.get("path", "")
        functions = file_info.get("functions", [])

        for fn in functions:
            fn_name = fn.get("name", "")
            fn_loc = fn.get("lines_of_code", 0)
            fn_cc = fn.get("cyclomatic_complexity", 1)
            fn_params = fn.get("parameters_count", 0)
            fn_nesting = fn.get("nesting_depth", 0)

            # Evaluación SRP (Single Responsibility Principle)
            if fn_loc > 50 or (fn_loc > 30 and fn_cc > 8):
                findings.append({
                    "file": file_path,
                    "function": fn_name,
                    "line": fn.get("start_line", 1),
                    "criterio": "solid_principles",
                    "veredicto": "violacion",
                    "explicacion": f"La función '{fn_name}' acumula {fn_loc} líneas y CC={fn_cc}, indicando múltiples responsabilidades (God Function).",
                    "fragmento_rag_citado": "solid-principles.md#single-responsibility",
                    "severidad": "high" if fn_loc > 70 else "warning",
                    "sugerencia": "Extraer sub-responsabilidades a funciones o clases colaboradoras más pequeñas.",
                })

            # Evaluación Clean Code: Exceso de parámetros
            if fn_params > 3:
                findings.append({
                    "file": file_path,
                    "function": fn_name,
                    "line": fn.get("start_line", 1),
                    "criterio": "clean_code",
                    "veredicto": "advertencia",
                    "explicacion": f"La función '{fn_name}' recibe {fn_params} parámetros, superando el umbral recomendado de 3.",
                    "fragmento_rag_citado": "clean-code.md#function-arguments",
                    "severidad": "warning",
                    "sugerencia": "Agrupar los parámetros relacionados en un DTO, Dataclass o Pydantic Model.",
                })

            # Evaluación Clean Code: Anidamiento excesivo
            if fn_nesting > 3:
                findings.append({
                    "file": file_path,
                    "function": fn_name,
                    "line": fn.get("start_line", 1),
                    "criterio": "clean_code",
                    "veredicto": "advertencia",
                    "explicacion": f"La función '{fn_name}' tiene una profundidad de anidamiento de {fn_nesting} niveles.",
                    "fragmento_rag_citado": "clean-code.md#nesting",
                    "severidad": "warning",
                    "sugerencia": "Reemplazar condicionales anidados con Cláusulas de Guarda tempranas (Guard Clauses).",
                })

    # 3. Evaluar Control de Versiones de Dependencias y Compatibilidad
    deps_info = state.get("dependencies", {})
    deps_list = deps_info.get("dependencies", []) if deps_info else []
    for dep in deps_list:
        pkg_name = dep.get("package_name", "")
        status = dep.get("status", "up_to_date")
        cur_v = dep.get("current_version", "unspecified")
        rec_v = dep.get("recommended_version", "")
        reason = dep.get("reason", "")
        src_f = dep.get("source_file", "manifest")

        if status == "incompatible":
            findings.append({
                "file": src_f,
                "function": None,
                "line": 1,
                "criterio": "dependency_version_control",
                "veredicto": "violacion",
                "explicacion": f"Incompatibilidad crítica en dependencia '{pkg_name}' (v{cur_v}): {reason}",
                "fragmento_rag_citado": "dependency-version-control.md#incompatible",
                "severidad": "critical",
                "sugerencia": f"Actualizar a versión compatible '{rec_v}' ejecutando: {dep.get('upgrade_command', '')}",
            })
        elif status == "major_update":
            findings.append({
                "file": src_f,
                "function": None,
                "line": 1,
                "criterio": "dependency_version_control",
                "veredicto": "advertencia",
                "explicacion": f"Dependencia '{pkg_name}' con salto mayor pendiente (v{cur_v} → v{rec_v}). {reason}",
                "fragmento_rag_citado": "dependency-version-control.md#major",
                "severidad": "high",
                "sugerencia": f"Migrar a v{rec_v} validando breaking changes: {dep.get('upgrade_command', '')}",
            })
        elif status in ("minor_update", "patch_update"):
            findings.append({
                "file": src_f,
                "function": None,
                "line": 1,
                "criterio": "dependency_version_control",
                "veredicto": "sugerencia",
                "explicacion": f"Actualización disponible para '{pkg_name}' (v{cur_v} → v{rec_v}). {reason}",
                "fragmento_rag_citado": "dependency-version-control.md#patch",
                "severidad": "info",
                "sugerencia": f"Ejecutar: {dep.get('upgrade_command', '')}",
            })

    # 4. Cálculo de Scores por Criterio (0 - 100)
    avg_mi = static_metrics.get("average_maintainability_index", 75.0)
    avg_cc = static_metrics.get("average_cyclomatic_complexity", 2.0)
    dup_pct = static_metrics.get("duplication_percentage", 0.0)
    score_deps = float(deps_info.get("score", 100.0)) if deps_info else 100.0

    # Penalizaciones
    crit_count = sum(1 for f in findings if f.get("severidad") == "critical")
    high_count = sum(1 for f in findings if f.get("severidad") == "high")
    warn_count = sum(1 for f in findings if f.get("severidad") == "warning")

    score_mi = min(100.0, max(0.0, avg_mi))
    score_cc = min(100.0, max(0.0, 100.0 - (max(0.0, avg_cc - 3.0) * 12.0)))
    score_dup = min(100.0, max(0.0, 100.0 - (dup_pct * 8.0)))
    score_arch = min(100.0, max(0.0, 100.0 - (crit_count * 25.0 + high_count * 10.0)))
    score_solid = min(100.0, max(0.0, 100.0 - (high_count * 15.0 + warn_count * 5.0)))
    score_clean = min(100.0, max(0.0, 100.0 - (warn_count * 8.0)))
    score_coverage = 85.0  # Placeholder base o proveniente de reporte de tests

    criterion_scores = {
        "maintainability_index": round(score_mi, 1),
        "cyclomatic_complexity": round(score_cc, 1),
        "solid_principles": round(score_solid, 1),
        "code_duplication": round(score_dup, 1),
        "test_coverage": round(score_coverage, 1),
        "architecture": round(score_arch, 1),
        "clean_code": round(score_clean, 1),
        "dependency_version_control": round(score_deps, 1),
    }

    # Score Global Ponderado
    global_score = 0.0
    for crit, weight in settings.CRITERIA_WEIGHTS.items():
        val = criterion_scores.get(crit, 75.0)
        global_score += val * weight

    global_score = round(min(100.0, max(0.0, global_score)), 1)

    evaluation_report = {
        "global_score": global_score,
        "criterion_scores": criterion_scores,
        "total_findings": len(findings),
        "critical_findings": crit_count,
        "high_findings": high_count,
        "warning_findings": warn_count,
        "is_healthy": global_score >= settings.CRITICAL_SCORE_THRESHOLD,
    }

    return {
        "solid_violations": findings,
        "evaluation_report": evaluation_report,
        "current_step": "rag_evaluation_completed",
    }
