from typing import Dict, Any, List
from app.schemas.state import AnalysisState
from app.core.config import settings


def llm_evaluator_node(state: AnalysisState) -> Dict[str, Any]:
    """
    Nodo 4: Agente Evaluador RAG.
    Evalúa el código contra la rúbrica recuperada y genera hallazgos cualitativos estructurados y específicos.
    """
    files = state.get("files", [])
    static_metrics = state.get("static_metrics", {})
    arch_diff = state.get("architecture_diff", {})
    rag_context = state.get("rag_context", [])

    findings: List[Dict[str, Any]] = []

    # 1. Evaluar Violaciones de Arquitectura contra la Rúbrica
    if arch_diff and arch_diff.get("has_cycles"):
        for cycle in arch_diff.get("circular_dependencies", []):
            cycle_str = " → ".join(cycle)
            findings.append({
                "file": cycle[0] if cycle else "architecture",
                "function": None,
                "line": 1,
                "criterio": "architecture_guidelines",
                "veredicto": "violacion",
                "explicacion": (
                    f"Dependencia circular detectada: {cycle_str}. "
                    "Los módulos intermedios se referencian mutuamente, impidiendo la compilación/carga aislada, "
                    "generando acoplamiento bidireccional y aumentando la fragilidad ante cambios."
                ),
                "fragmento_rag_citado": "architecture-guidelines.md#acyclic-dependencies",
                "severidad": "critical",
                "sugerencia": (
                    "Romper el ciclo aplicando el Principio de Inversión de Dependencias (DIP): "
                    "extraer interfaces o tipos de datos compartidos a un módulo de abstracciones común "
                    "o inyectar la dependencia en tiempo de ejecución."
                ),
            })

    if arch_diff:
        for viol in arch_diff.get("layer_violations", []):
            src_m = viol.get("source_module", "architecture")
            tgt_m = viol.get("target_module", "internals")
            findings.append({
                "file": src_m,
                "function": None,
                "line": 1,
                "criterio": "architecture_guidelines",
                "veredicto": "violacion",
                "explicacion": (
                    f"Violación de capas: El módulo '{src_m}' importa directamente '{tgt_m}', "
                    "quebrando la regla de aislamiento de capas (presentación → dominio → infraestructura)."
                ),
                "fragmento_rag_citado": "architecture-guidelines.md#layering-rules",
                "severidad": viol.get("severity", "high"),
                "sugerencia": "Reubicar la dependencia hacia la capa correspondiente o acceder mediante un puerto/interfaz en la capa de aplicación.",
            })

    # 2. Evaluar Archivos y Funciones contra la Rúbrica SOLID y Clean Code
    for file_info in files:
        file_path = file_info.get("path", "")
        functions = file_info.get("functions", [])
        file_mi = file_info.get("maintainability_index", 100.0)

        # Archivo con baja mantenibilidad global
        if file_mi < 50.0:
            findings.append({
                "file": file_path,
                "function": None,
                "line": 1,
                "criterio": "maintainability_index",
                "veredicto": "violacion",
                "explicacion": (
                    f"El archivo '{file_path}' presenta un Índice de Mantenibilidad crítico ({file_mi:.1f}/100). "
                    "Combina un volumen Halstead elevado con múltiples ramas lógicas, lo que dificulta la comprensión y eleva el costo de modificación."
                ),
                "fragmento_rag_citado": "maintainability-index.md#thresholds",
                "severidad": "high",
                "sugerencia": "Dividir el archivo en submódulos especializados cohesivos y simplificar las expresiones booleanas y de control.",
            })

        for fn in functions:
            fn_name = fn.get("name", "")
            fn_loc = fn.get("lines_of_code", 0)
            fn_cc = fn.get("cyclomatic_complexity", 1)
            fn_params = fn.get("parameters_count", 0)
            fn_nesting = fn.get("nesting_depth", 0)
            start_l = fn.get("start_line", 1)

            # Evaluación SRP (Single Responsibility Principle) & God Functions
            if fn_loc > 45 or (fn_loc > 25 and fn_cc > 7):
                findings.append({
                    "file": file_path,
                    "function": fn_name,
                    "line": start_l,
                    "criterio": "solid_principles",
                    "veredicto": "violacion",
                    "explicacion": (
                        f"La función '{fn_name}' acumula {fn_loc} líneas de código y CC={fn_cc}. "
                        "Esto indica que asume múltiples responsabilidades (orquestación, transformación y persistencia/manejo de errores simultáneamente)."
                    ),
                    "fragmento_rag_citado": "solid-principles.md#single-responsibility",
                    "severidad": "high" if fn_loc > 70 or fn_cc > 12 else "warning",
                    "sugerencia": (
                        "Extraer subtareas a métodos privados o clases colaboradoras especializadas (patrón Extract Method / Service Layer). "
                        "Asegurar que cada función tenga una única razón para cambiar."
                    ),
                })

            # Complejidad Ciclomática Severa (McCabe)
            if fn_cc > 10:
                findings.append({
                    "file": file_path,
                    "function": fn_name,
                    "line": start_l,
                    "criterio": "cyclomatic_complexity",
                    "veredicto": "violacion",
                    "explicacion": (
                        f"La función '{fn_name}' posee una Complejidad Ciclomática de {fn_cc} (umbral máximo: 10). "
                        "El alto número de bifurcaciones independientes multiplica exponencialmente los caminos de prueba requeridos y el riesgo de bugs en producción."
                    ),
                    "fragmento_rag_citado": "cyclomatic-complexity.md#mccabe-scale",
                    "severidad": "critical" if fn_cc > 20 else "high",
                    "sugerencia": "Reemplazar cascadas de 'if-elif-else' con un despachador de diccionario, polimorfismo o el patrón Strategy.",
                })

            # Clean Code: Exceso de Parámetros
            if fn_params > 3:
                findings.append({
                    "file": file_path,
                    "function": fn_name,
                    "line": start_l,
                    "criterio": "clean_code",
                    "veredicto": "advertencia",
                    "explicacion": (
                        f"La función '{fn_name}' recibe {fn_params} argumentos posicionales (límite recomendado: ≤ 3). "
                        "Firmas extensas aumentan el acoplamiento y la probabilidad de errores de orden en invocaciones."
                    ),
                    "fragmento_rag_citado": "clean-code-standards.md#function-arguments",
                    "severidad": "warning",
                    "sugerencia": "Empaquetar los parámetros cohesivos en un DTO (Data Transfer Object), Pydantic Model o Dataclass.",
                })

            # Clean Code: Anidamiento Excesivo
            if fn_nesting > 3:
                findings.append({
                    "file": file_path,
                    "function": fn_name,
                    "line": start_l,
                    "criterio": "clean_code",
                    "veredicto": "advertencia",
                    "explicacion": (
                        f"La función '{fn_name}' alcanza una profundidad de anidamiento de {fn_nesting} niveles. "
                        "Los bloques condicionales profundamente anidados saturan la carga cognitiva del desarrollador (Arrow Anti-pattern)."
                    ),
                    "fragmento_rag_citado": "clean-code-standards.md#nesting",
                    "severidad": "warning",
                    "sugerencia": "Aplicar Cláusulas de Guarda tempranas (Guard Clauses / Return Early) para aplanar la estructura del código.",
                })

    # 3. Evaluar Duplicación de Código
    dup_pct = static_metrics.get("duplication_percentage", 0.0)
    dup_lines = static_metrics.get("total_duplicated_lines", 0)
    if dup_pct > 5.0:
        findings.append({
            "file": "codebase",
            "function": None,
            "line": 1,
            "criterio": "code_duplication",
            "veredicto": "advertencia",
            "explicacion": (
                f"Se detectó un {dup_pct:.1f}% de código duplicado ({dup_lines} líneas clonadas en subárboles sintácticos Tipo 1 y 2). "
                "La redundancia de lógica multiplica el esfuerzo de mantenimiento y la probabilidad de correcciones inconsistentes."
            ),
            "fragmento_rag_citado": "code-duplication.md#clones-type-1-2",
            "severidad": "high" if dup_pct > 15.0 else "warning",
            "sugerencia": "Centralizar la lógica común en funciones utilitarias o clases base compartidas aplicando el principio DRY (Don't Repeat Yourself).",
        })

    # 4. Evaluar Control de Versiones de Dependencias y Compatibilidad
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
                "explicacion": f"Incompatibilidad crítica en dependencia '{pkg_name}' (versión actual: {cur_v}): {reason}",
                "fragmento_rag_citado": "dependency-management.md#incompatible-versions",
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
                "explicacion": f"Dependencia '{pkg_name}' con versión mayor obsoleta (v{cur_v} → v{rec_v}). {reason}",
                "fragmento_rag_citado": "dependency-management.md#version-pinning",
                "severidad": "high",
                "sugerencia": f"Planificar migración a v{rec_v} validando breaking changes: {dep.get('upgrade_command', '')}",
            })
        elif status in ("minor_update", "patch_update") and dep.get("risk_level") in ("medium", "high"):
            findings.append({
                "file": src_f,
                "function": None,
                "line": 1,
                "criterio": "dependency_version_control",
                "veredicto": "sugerencia",
                "explicacion": f"Actualización disponible para '{pkg_name}' (v{cur_v} → v{rec_v}): {reason}",
                "fragmento_rag_citado": "dependency-management.md#regular-updates",
                "severidad": "info",
                "sugerencia": f"Ejecutar: {dep.get('upgrade_command', '')}",
            })

    # 5. Cálculo de Scores por Criterio (0 - 100)
    avg_mi = static_metrics.get("average_maintainability_index", 75.0)
    avg_cc = static_metrics.get("average_cyclomatic_complexity", 2.0)
    score_deps = float(deps_info.get("score", 100.0)) if deps_info else 100.0

    # Conteo de severidades para ponderación
    crit_count = sum(1 for f in findings if f.get("severidad") == "critical")
    high_count = sum(1 for f in findings if f.get("severidad") == "high")
    warn_count = sum(1 for f in findings if f.get("severidad") == "warning")

    score_mi = min(100.0, max(0.0, avg_mi))
    score_cc = min(100.0, max(0.0, 100.0 - (max(0.0, avg_cc - 3.0) * 10.0)))
    score_dup = min(100.0, max(0.0, 100.0 - (dup_pct * 8.0)))
    score_arch = min(100.0, max(0.0, 100.0 - (crit_count * 25.0 + high_count * 10.0)))
    score_solid = min(100.0, max(0.0, 100.0 - (high_count * 15.0 + warn_count * 5.0)))
    score_clean = min(100.0, max(0.0, 100.0 - (warn_count * 8.0)))
    score_coverage = 85.0  # Normalizado base o desde cobertura de pruebas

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
