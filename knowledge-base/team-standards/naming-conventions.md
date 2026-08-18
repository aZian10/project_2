# Estándar de Equipo: Convenciones de Nomenclatura (Naming Conventions)

**Identificador:** `naming_conventions`  
**Tipo:** `team_standard`  
**Categoría:** Guías de Estilo Internas  
**Versión:** 1.0  

---

## 1. Convenciones por Lenguaje y Ámbito

### 1.1 Python
- **Módulos y Paquetes:** `snake_case` en minúsculas (ej. `order_service.py`, `auth_utils/`).
- **Clases y Modelos:** `PascalCase` (ej. `UserRepository`, `AnalysisState`).
- **Funciones y Métodos:** `snake_case` descriptivo (ej. `calculate_total()`, `find_by_email()`).
- **Constantes:** `UPPER_SNAKE_CASE` (ej. `MAX_RETRY_COUNT`, `DEFAULT_PAGE_SIZE`).
- **Variables privadas/protegidas:** Prefijo simple `_leading_underscore`.

### 1.2 TypeScript / JavaScript
- **Archivos de Componentes:** `PascalCase.tsx` (ej. `RepoSelector.tsx`, `MetricsDashboard.tsx`).
- **Archivos de utilidades/hooks:** `kebab-case.ts` o `camelCase.ts` (ej. `use-analysis-stream.ts`, `formatters.ts`).
- **Funciones y Variables:** `camelCase` (ej. `fetchRepoMetrics`, `isLoading`).
- **Tipos e Interfaces:** `PascalCase` (ej. `AnalysisResult`, `FindingItem`).

---

## 2. Reglas de Claridad Semántica
- Evitar abreviaturas que no sean universales en el dominio (usar `repository` en vez de `repo_mgr_inst`).
- Las colecciones o arrays deben estar en plural (ej. `users`, `active_jobs`).
- Las variables booleanas deben comenzar con prefijos afirmativos (`is_active`, `has_permission`, `can_execute`).
