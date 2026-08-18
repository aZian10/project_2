# Arquitectura: Agente de Revisión de Código y Documentación Viva

**Codename sugerido:** CodeSentinel
**Autor:** Diseño de arquitectura IA/Automatización
**Versión:** 1.0

---

## 1. Resumen del problema y enfoque de solución

El código cambia constantemente; la documentación y las guías de estándares se desactualizan y generan deuda técnica invisible. La solución combina tres piezas que se refuerzan entre sí:

1. **Una app (panel de control)** para que los desarrolladores disparen y visualicen evaluaciones de repos.
2. **Una automatización (pipeline de agentes)** que corre por evento (push/PR) o por cron, analiza el código y actualiza una base de conocimiento.
3. **Un sistema RAG** que contiene los criterios de calidad (SOLID, Clean Code, arquitectura, complejidad, etc.) y sirve como "rúbrica" contra la cual el LLM evalúa el código — no evalúa "a ojo", evalúa contra estándares recuperados.

El diseño es **agnóstico de lenguaje**: usa parsers universales (Tree-sitter) + herramientas de análisis estático específicas por lenguaje, orquestadas por un grafo de agentes en LangGraph.

---

## 2. Vista de arquitectura de alto nivel

```mermaid
flowchart TB
    subgraph Cliente
        UI[Panel Web - Next.js/React]
    end

    subgraph API["Backend API (FastAPI)"]
        GW[API Gateway / Auth]
        ORCH[Orquestador LangGraph]
    end

    subgraph Ingesta
        CLONE[Servicio de Clonado - repo aislado en contenedor]
        PARSE[Parser Multi-lenguaje - Tree-sitter]
        STATIC[Analizadores estáticos por lenguaje]
    end

    subgraph Agentes["Grafo de Agentes (LangGraph)"]
        A1[Agente Recolector de Métricas]
        A2[Agente de Semántica/Arquitectura]
        A3[Agente Evaluador RAG - SOLID/Clean Code]
        A4[Agente Documentador]
        A5[Agente Sintetizador de Reporte]
    end

    subgraph RAG["Sistema RAG"]
        VDB[(Vector Store - pgvector/Qdrant)]
        DOCS[Base de Conocimiento: criterios, estándares, ADRs]
    end

    subgraph Datos
        PG[(PostgreSQL - métricas, historial)]
        BLOB[(Object Storage - reportes, snapshots)]
    end

    subgraph Triggers
        WEBHOOK[Webhook GitHub/GitLab - push, PR]
        CRON[Scheduler - Celery Beat / GitHub Actions]
    end

    UI -->|pega link del repo| GW --> ORCH
    WEBHOOK --> ORCH
    CRON --> ORCH
    ORCH --> CLONE --> PARSE --> STATIC
    ORCH --> A1 --> A2 --> A3
    A3 <-->|retrieval| VDB
    DOCS --> VDB
    A3 --> A4 --> A5
    A5 --> PG
    A5 --> BLOB
    A5 --> DOCS
    UI <-->|consulta métricas/reportes| PG
    UI <-->|chat sobre cambios| ORCH
```

**Idea clave:** el mismo grafo de agentes se dispara desde 3 entradas: la UI (link pegado manualmente), un webhook de Git (evento) y un scheduler (cron). Todas convergen al mismo orquestador — evita lógica duplicada.

---

## 3. Stack tecnológico recomendado

| Capa | Tecnología | Justificación |
|---|---|---|
| Orquestación de agentes | **LangGraph** | Necesitas estado persistente, ciclos condicionales (ej. "si la cobertura no se pudo calcular, reintentar con otra estrategia"), y checkpoints para reanudar análisis largos de repos grandes. LangGraph modela esto como grafo de estados, mejor que las cadenas lineales de LangChain puro. |
| Utilidades RAG / loaders / retrievers | **LangChain** | Se usa *dentro* de los nodos de LangGraph como librería de utilidades: text splitters, integraciones de vector store, embeddings, no como orquestador principal. |
| LLM | **OpenAI (GPT-4.1 / GPT-4o o el modelo de razonamiento vigente)** | Function calling maduro, buen soporte de contexto largo para analizar archivos completos. |
| Embeddings | `text-embedding-3-large` (OpenAI) | Consistencia con el resto del stack, buen rendimiento en código + texto técnico. |
| Vector store | **pgvector** (si ya usan Postgres) o **Qdrant** (si esperan escalar mucho) | pgvector simplifica infra si ya tienen Postgres para métricas; Qdrant si necesitan filtrado híbrido avanzado. |
| Parsing multi-lenguaje | **Tree-sitter** (via `tree-sitter-languages`) | Un solo parser universal con gramáticas para 40+ lenguajes; permite AST real sin depender de un linter por lenguaje. |
| Métricas estáticas | Ver tabla en sección 8 (por lenguaje) | Cada ecosistema tiene su propia herramienta madura; se normalizan a un esquema común. |
| Backend API | **FastAPI** (Python) | Se integra nativo con LangGraph/LangChain, async, tipado. |
| Frontend | **Next.js + Tailwind + shadcn/ui** | Dashboard interactivo, SSR para carga rápida de métricas. |
| Cola de trabajo | **Celery + Redis** (o RQ) | Análisis de repos es pesado; debe ser asíncrono con progreso en tiempo real (WebSocket/SSE al UI). |
| Ejecución aislada | **Contenedores efímeros (Docker/gVisor) o sandboxes tipo Firecracker** | Clonar y ejecutar analizadores sobre código de terceros es riesgo de seguridad; nunca se ejecuta el código del repo, solo se analiza estáticamente. |
| Base de datos relacional | **PostgreSQL** | Historial de métricas, tendencias, auditoría. |
| CI/CD hook | **GitHub App / GitLab webhook** | Trigger por evento en push/PR. |

---

## 4. La App: Panel de Control

### 4.1 Flujo de usuario
1. El desarrollador pega el link del repo (o selecciona uno ya conectado vía GitHub App).
2. El sistema valida acceso (OAuth/token), dispara el job de forma asíncrona y muestra progreso en vivo (SSE/WebSocket): "Clonando → Parseando → Calculando métricas → Evaluando con IA → Generando resumen".
3. Al terminar, el panel muestra:
   - **Score global de salud del código** (0–100, ponderado de los 8 criterios).
   - **Mapa de calor de complejidad** por archivo/función.
   - **Lista de funciones/clases complejas** con explicación del LLM (no solo el número, sino *por qué* es compleja y sugerencia de refactor).
   - **Resumen de cambios arquitectónicos recientes** (generado por el Agente de Semántica comparando snapshots de AST entre commits).
   - **Violaciones de principios SOLID** detectadas, con cita del archivo/línea.
   - **Historial/tendencia** de cada métrica en el tiempo (gráfico de línea).
   - **Chat contextual**: el desarrollador puede preguntar "¿por qué bajó el índice de mantenibilidad esta semana?" y el agente responde usando RAG sobre el historial + documentación.

### 4.2 Módulos del frontend
- `RepoSelector`: input de URL + selector de repos conectados.
- `AnalysisProgress`: stream en vivo del pipeline (vía SSE).
- `MetricsDashboard`: tarjetas por criterio (los 8 definidos en sección 9).
- `ComplexityHeatmap`: visualización por archivo (treemap).
- `ArchitectureSummary`: timeline de cambios arquitectónicos con resúmenes generados.
- `ChatPanel`: RAG conversacional sobre el repo analizado.

### 4.3 API REST/eventos expuestos por el backend
```
POST   /api/repos/analyze          { repo_url, branch? }      -> dispara job, retorna job_id
GET    /api/repos/analyze/{job_id}/stream                     -> SSE con progreso
GET    /api/repos/{repo_id}/metrics                           -> últimas métricas
GET    /api/repos/{repo_id}/metrics/history                   -> series de tiempo
GET    /api/repos/{repo_id}/complexity                        -> funciones complejas
GET    /api/repos/{repo_id}/architecture-summary               -> último resumen
POST   /api/repos/{repo_id}/chat                              -> chat RAG contextual
GET    /api/repos/{repo_id}/knowledge                         -> docs generados/actualizados
```

---

## 5. La Automatización: Pipeline de Actualización Autónoma

### 5.1 Disparadores (triggers)
- **Por evento:** webhook de GitHub/GitLab en `push` a rama principal y en `pull_request` (para comentar el PR con el reporte).
- **Por cron:** ej. cada noche, re-escaneo completo de repos "vigilados" para detectar drift de documentación (código que cambió pero la doc no).
- **Manual:** desde la UI (caso descrito en sección 4).

### 5.2 Etapas del pipeline
1. **Clonado aislado**: `git clone --depth=N` dentro de un contenedor efímero sin acceso a red saliente (excepto para el propio LLM), se destruye al terminar.
2. **Detección de lenguajes**: por extensión + heurística (ej. `linguist`).
3. **Parsing AST universal (Tree-sitter)**: genera un árbol sintáctico normalizado por archivo, independiente del lenguaje.
4. **Extracción semántica**: de cada AST se extraen:
   - Firmas de funciones/clases, imports, dependencias entre módulos.
   - Docstrings/comentarios existentes (para detectar los que ya no corresponden al código).
   - Grafo de dependencias del proyecto.
5. **Métricas estáticas** (ver sección 8) corridas en paralelo por lenguaje.
6. **Diff semántico entre commits**: compara el AST/grafo de dependencias actual contra el snapshot anterior almacenado, para detectar cambios arquitectónicos reales (no solo diffs de texto) — ej. "se introdujo una nueva dependencia circular entre `orders` y `billing`".
7. **Evaluación cualitativa vía RAG + LLM**: el LLM recibe el código relevante + los fragmentos de la base de conocimiento (SOLID, Clean Code, guías internas del equipo) recuperados por similitud, y emite juicio estructurado (JSON) por archivo/función.
8. **Actualización de la base de conocimiento**:
   - Genera/actualiza documentación técnica (docstrings faltantes, README de módulo, diagramas de arquitectura en Mermaid).
   - Genera un **ADR (Architecture Decision Record)** automático cuando detecta un cambio arquitectónico significativo.
   - Re-indexa esos documentos nuevos en el vector store (para que el RAG del chat los use después).
9. **Persistencia y notificación**: guarda métricas en Postgres, sube reportes a object storage, comenta en el PR (si aplica), notifica en Slack/Teams si el score cae por debajo de un umbral.

### 5.3 Por qué LangGraph aquí
Este pipeline no es lineal: hay bifurcaciones (ej. "si no hay tests, saltar cálculo de cobertura pero marcarlo como hallazgo crítico"), reintentos (parseo falla en un archivo raro → aislar y continuar sin bloquear todo el job) y estado compartido entre nodos (el AST se reutiliza en 3 agentes distintos). LangGraph maneja esto de forma explícita con nodos, aristas condicionales y un estado tipado (`TypedDict` o `Pydantic`).

---

## 6. Orquestación con LangGraph: diseño del grafo

### 6.1 Estado compartido (esquema)
```python
class AnalysisState(TypedDict):
    repo_url: str
    branch: str
    local_path: str
    languages_detected: list[str]
    files: list[FileNode]              # AST + metadata por archivo
    static_metrics: dict                # resultados crudos por herramienta
    complexity_findings: list[dict]
    solid_violations: list[dict]
    architecture_diff: dict | None
    rag_context: list[Document]         # chunks recuperados
    evaluation_report: dict             # scoring final estructurado
    generated_docs: list[dict]          # docs/ADRs generados
    errors: list[str]
    retry_count: int
```

### 6.2 Nodos del grafo
```
clone_repo
  -> detect_languages
  -> parse_ast (fan-out por archivo, con límite de concurrencia)
  -> [condicional] parse_error? -> isolate_and_continue : run_static_analyzers
run_static_analyzers (fan-out por lenguaje: radon, eslint, gocyclo, etc.)
  -> normalize_metrics (a esquema común)
  -> compute_architecture_diff (vs. snapshot anterior en BD)
  -> retrieve_rag_context (embed del código + query a vector store con los criterios)
  -> evaluate_with_llm (evaluación estructurada contra rúbrica RAG)
  -> [condicional] score < umbral_critico? -> generate_alert : continue
  -> generate_documentation (docstrings, ADRs, resumen arquitectónico)
  -> reindex_knowledge_base (upsert al vector store)
  -> persist_results
  -> notify (Slack/PR comment)
END
```

### 6.3 Por qué separar LangGraph (orquestador) de LangChain (utilidades)
- **LangGraph** decide *el flujo*: qué nodo sigue, cuándo reintentar, cuándo paralelizar, cómo persiste el checkpoint si el análisis de un repo grande se corta a mitad de camino (LangGraph soporta *checkpointing* para reanudar sin repetir todo).
- **LangChain** se usa *dentro* de nodos puntuales: `RecursiveCharacterTextSplitter` para chunking de docs, `PGVector`/`Qdrant` wrapper como retriever, `ChatOpenAI` como cliente del LLM con function calling.

---

## 7. Sistema RAG: diseño

### 7.1 Propósito
El RAG no es un chatbot genérico: es la **rúbrica viva** contra la que se evalúa el código. Contiene:
- Definiciones y umbrales de cada criterio de calidad (sección 9).
- Principios SOLID con ejemplos de violación/cumplimiento.
- Guías de Clean Code (naming, funciones pequeñas, evitar side-effects, etc.).
- Estándares de arquitectura del equipo (capas permitidas, dependencias prohibidas, patrones aprobados).
- Documentación generada previamente (ADRs, resúmenes de módulos) — así el sistema aprende de sus propias evaluaciones pasadas.

### 7.2 Estructura de la base de conocimiento
```
/knowledge-base
  /criteria
    maintainability-index.md
    code-duplication.md
    test-coverage.md
    defect-density.md
    change-failure-rate.md
    solid-principles.md
    architecture-guidelines.md
    cyclomatic-complexity.md
    clean-code.md
  /adrs
    ADR-0001-...md   (generados automáticamente)
  /module-docs
    orders-service.md (generados/actualizados automáticamente)
  /team-standards
    naming-conventions.md
    layering-rules.md
```

### 7.3 Pipeline de indexación
1. **Chunking**: por sección semántica (headers Markdown), no por tamaño fijo ciego — cada chunk conserva contexto de "a qué criterio pertenece".
2. **Metadata por chunk**: `{criterio, tipo (regla|ejemplo|umbral), lenguaje_aplicable, version}`.
3. **Embeddings**: `text-embedding-3-large`, almacenados con metadata para permitir *filtrado híbrido* (ej. "solo chunks de tipo 'umbral' para el criterio 'cyclomatic_complexity'").
4. **Re-indexación incremental**: cada vez que el agente documentador genera contenido nuevo (ADR, doc de módulo), se hace *upsert* inmediato — la base de conocimiento crece sola con cada corrida.

### 7.4 Recuperación durante la evaluación
Para cada archivo/función analizada, el nodo `retrieve_rag_context`:
1. Construye una query combinando: tipo de hallazgo preliminar (ej. "función con alta complejidad ciclomática en Python") + el propio snippet de código.
2. Recupera top-k chunks filtrados por `criterio` relevante y, si aplica, por `lenguaje_aplicable`.
3. Pasa esos chunks como contexto al LLM junto con instrucciones de **salida estructurada (JSON/function calling)**, para que el juicio esté anclado a la rúbrica y no sea una opinión libre del modelo.

### 7.5 Ejemplo de salida estructurada del evaluador
```json
{
  "file": "src/orders/service.py",
  "function": "process_order",
  "findings": [
    {
      "criterio": "solid_srp",
      "veredicto": "violacion",
      "explicacion": "La función mezcla validación, cálculo de impuestos y persistencia.",
      "fragmento_rag_citado": "solid-principles.md#single-responsibility",
      "severidad": "alta",
      "sugerencia": "Extraer TaxCalculator y OrderRepository como colaboradores separados."
    }
  ],
  "cyclomatic_complexity": 14,
  "maintainability_index": 52
}
```

---

## 8. Motor de análisis multi-lenguaje

**Estrategia de dos capas** para soportar "todo tipo de lenguajes":

1. **Capa universal (siempre corre):** Tree-sitter genera el AST para más de 40 lenguajes con la misma API. De ahí se derivan métricas *lenguaje-agnósticas*: profundidad de anidamiento, longitud de función, número de parámetros, fan-in/fan-out, detección de duplicación (vía hashing de subárboles normalizados — técnica tipo `jscpd`/`PMD CPD` pero generalizada).
2. **Capa específica (se activa según lenguaje detectado):** herramientas maduras del ecosistema, todas normalizadas a un esquema común (`{metric, value, file, line, severity}`):

| Lenguaje | Complejidad/Mantenibilidad | Duplicación | Cobertura |
|---|---|---|---|
| Python | `radon`, `xenon` | `jscpd` / AST-hash propio | `coverage.py` |
| JS/TS | `eslint` + `complexity` plugin | `jscpd` | `istanbul/nyc` |
| Java | `PMD`, `Checkstyle` | `PMD CPD` | `JaCoCo` |
| Go | `gocyclo`, `staticcheck` | `dupl` | `go test -cover` |
| C#/.NET | Roslyn analyzers | `PMD CPD` | `coverlet` |
| Ruby | `flog`, `rubocop` | `flay` | `simplecov` |
| Otros (Rust, PHP, Kotlin, etc.) | fallback a métricas universales de Tree-sitter | AST-hash propio | se marca como "no disponible" si no hay reporte de cobertura en el repo |

Cuando no existe herramienta específica, el sistema **no falla**: usa las métricas universales de Tree-sitter y lo declara explícitamente en el reporte ("cobertura no calculable: no se encontró reporte de tests en este repo").

---

## 9. Criterios de evaluación: definición, cómo se miden y quién los mide

| # | Criterio | Cómo se mide | Fuente | Umbral sugerido (configurable en RAG) |
|---|---|---|---|---|
| 1 | **Índice de Mantenibilidad** | Fórmula estándar (Halstead Volume, complejidad ciclomática, LOC) vía `radon`/equivalente; para lenguajes sin herramienta, cálculo propio sobre AST de Tree-sitter | Herramienta estática | ≥ 65 aceptable, < 40 crítico |
| 2 | **Duplicación de Código** | Hashing de subárboles AST normalizados (ignora nombres de variables) para detectar clones tipo 1-3 | Herramienta estática + AST propio | < 5% del código duplicado |
| 3 | **Cobertura de Pruebas** | Parseo de reportes nativos (`coverage.xml`, `lcov.info`, `jacoco.xml`) si existen en el repo/CI | Reportes externos del repo | ≥ 80% líneas críticas |
| 4 | **Densidad de Defectos** | Bugs/issues cerrados como "bug" (vía API de GitHub/Jira) ÷ KLOC, en ventana de tiempo | Integración con issue tracker | < 1 defecto/KLOC/mes |
| 5 | **Tasa de Fallos en Cambios** | (# deploys que causaron rollback o hotfix) ÷ (# deploys totales), vía historial de CI/CD | Integración CI/CD | < 15% (referencia DORA) |
| 6 | **Principios SOLID** | LLM + RAG: analiza clases/módulos contra definiciones y ejemplos de `solid-principles.md`, cita la violación específica | LLM anclado en RAG | Sin violaciones de severidad alta |
| 7 | **Arquitectura** | Grafo de dependencias del proyecto (extraído de imports) comparado contra `architecture-guidelines.md` (capas permitidas); detecta ciclos y dependencias prohibidas | AST + grafo + RAG | 0 dependencias circulares, 0 violaciones de capas |
| 8 | **Complejidad Ciclomática** | Cálculo directo sobre AST (conteo de nodos de decisión) — universal, no depende de herramienta externa | AST Tree-sitter | ≤ 10 por función (referencia McCabe) |
| 9 | **Clean Code** | LLM + RAG: evalúa naming, tamaño de función, side-effects, comentarios obsoletos vs. `clean-code.md` | LLM anclado en RAG | Sin hallazgos de severidad alta |

**Score global**: promedio ponderado configurable (ej. Mantenibilidad 20%, SOLID 15%, Complejidad 15%, Duplicación 10%, Cobertura 15%, Arquitectura 15%, Clean Code 10%). Los pesos se guardan en config del equipo, no hardcodeados.

> Nota importante: los criterios 4 y 5 (Densidad de Defectos, Tasa de Fallos en Cambios) **no se calculan del código estático** — requieren integración con el issue tracker y el historial de CI/CD del repo. Esto debe reflejarse claramente en la UI cuando esas integraciones no estén conectadas ("dato no disponible: conecta tu tracker de issues").

---

## 10. Flujo end-to-end: usuario pega el link

```mermaid
sequenceDiagram
    participant U as Desarrollador
    participant UI as Panel
    participant API as FastAPI
    participant Q as Cola (Celery)
    participant G as LangGraph
    participant RAG as Vector Store
    participant LLM as OpenAI

    U->>UI: Pega URL del repo
    UI->>API: POST /repos/analyze
    API->>Q: Encola job (job_id)
    API-->>UI: 202 Accepted + job_id
    UI->>API: GET /stream (SSE)
    Q->>G: invoke(AnalysisState inicial)
    G->>G: clone -> parse -> static_metrics
    G->>RAG: retrieve(criterios relevantes)
    RAG-->>G: chunks de rúbrica
    G->>LLM: evaluate(código + chunks, salida estructurada)
    LLM-->>G: JSON de hallazgos
    G->>G: generate_docs, reindex, persist
    G-->>API: resultado final
    API-->>UI: evento SSE "completado" + resumen
    UI->>U: Muestra dashboard con métricas y hallazgos
```

Tiempo esperado: para repos medianos (< 50k LOC), el análisis estático es rápido (segundos a pocos minutos); la evaluación LLM se paraleliza por archivo/módulo con límite de concurrencia para no exceder rate limits de OpenAI.

---

## 11. Modelo de datos (resumen)

```
repos(id, url, name, default_branch, connected_at)
analysis_runs(id, repo_id, commit_sha, triggered_by[manual|webhook|cron], status, started_at, finished_at)
metrics(id, run_id, criterio, valor, umbral_config, severidad)
findings(id, run_id, file_path, function_name, criterio, veredicto, explicacion, rag_source, severidad)
architecture_diffs(id, run_id, resumen, dependencias_nuevas, dependencias_rotas, ciclos_detectados)
generated_docs(id, repo_id, tipo[adr|module_doc], path, contenido, vector_indexed_at)
knowledge_chunks(id, doc_path, criterio, tipo, contenido, embedding, version)
```

---

## 12. Seguridad y consideraciones operativas

- **Nunca se ejecuta el código del repositorio analizado** — solo se parsea (AST) y se corren analizadores estáticos de solo lectura. Esto evita el vector de ataque más obvio (repo malicioso con código que se ejecuta).
- Clonado en **contenedores efímeros sin red saliente** (excepto el propio pipeline hacia OpenAI/vector store), destruidos post-análisis.
- **Secretos y tokens** de acceso a repos privados se guardan cifrados (ej. Vault/KMS), nunca se pasan al prompt del LLM.
- **Rate limiting y control de costos**: cachear resultados por `commit_sha` — si ya se analizó ese commit exacto, no se vuelve a llamar al LLM.
- **Redacción de datos sensibles**: si el repo contiene strings que parecen secretos (API keys, passwords hardcodeados), se detectan con regex/entropy check *antes* de mandarlos al LLM, y se enmascaran.

---

## 13. Roadmap de implementación sugerido

1. **Fase 1 — Fundaciones:** repo clone + Tree-sitter + métricas universales (complejidad ciclomática, duplicación) + Postgres + UI mínima con score global.
2. **Fase 2 — RAG:** cargar base de conocimiento (criterios), indexar, conectar evaluador LLM para SOLID/Clean Code/Arquitectura.
3. **Fase 3 — Automatización:** webhooks de GitHub/GitLab, comentarios automáticos en PR, cron para re-scan nocturno.
4. **Fase 4 — Documentación autónoma:** generación de ADRs y docs de módulo, re-indexación automática.
5. **Fase 5 — Integraciones de proceso:** conectar issue tracker (densidad de defectos) y CI/CD (tasa de fallos en cambios) para completar los 8 criterios.
6. **Fase 6 — Chat conversacional** sobre el historial del repo usando el mismo RAG.

---

## 14. Siguiente paso recomendado

Antes de escribir código, valida con tu equipo: (a) los **pesos** del score global por criterio, (b) qué **integraciones** ya tienen disponibles (GitHub App, Jira, CI/CD) para no bloquear la Fase 1 esperando accesos, y (c) el **umbral de severidad** que dispara notificación automática — eso evita retrabajo en la Fase 2 en adelante.
