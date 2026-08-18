# 🛡️ CodeSentinel — AI-Powered Code Review & Live Documentation Platform

[![Python](https://img.shields.io/badge/Python-3.12%2B%20%7C%203.13-blue.svg?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.0.30%2B-orange.svg?logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![React](https://img.shields.io/badge/React-18.3-61DAFB.svg?logo=react&logoColor=black)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5.4-646CFF.svg?logo=vite&logoColor=white)](https://vitejs.dev)
[![Tests](https://img.shields.io/badge/Tests-33%2F33%20Passing-brightgreen.svg?logo=pytest&logoColor=white)](https://pytest.org)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

> **CodeSentinel** es una plataforma autónoma y multi-lenguaje de auditoría continua de código, evaluación cualitativa con **RAG (Retrieval-Augmented Generation)** y orquestación de agentes con **LangGraph**. Evalúa repositorios contra una base de conocimiento técnica formal, genera **Architecture Decision Records (ADRs)** en tiempo real, enmascara secretos y publica comentarios estructurados en Pull Requests de GitHub y GitLab.

---

## 🌟 Características Principales

- **🔬 Evaluación de 8 Criterios de Calidad**:
  1. **Índice de Mantenibilidad (MI)**: Basado en fórmulas estándar Halstead / McCabe / LOC (SEI / Radon).
  2. **Complejidad Ciclomática (CC)**: Análisis de ramas de decisión por función (McCabe).
  3. **Principios SOLID**: Juicios evaluados por LLM contra rúbricas RAG (SRP, OCP, LSP, ISP, DIP).
  4. **Duplicación de Código**: Detección de clones sintácticos Tipo 1 y Tipo 2 mediante hashing de subárboles.
  5. **Directrices de Arquitectura**: Grafo de dependencias con detección de ciclos (DFS) y violaciones de capas.
  6. **Estándares Clean Code**: Detección de efectos secundarios, nomenclatura y acoplamiento.
  7. **Cobertura de Pruebas**: Normalización de reportes de cobertura.
  8. **Métricas DORA & Densidad de Defectos**: Cálculo de *Change Failure Rate* y defectos por KLOC.

- **🤖 Pipeline de Agentes con LangGraph**:
  - `clone_node` ➔ `static_analysis_node` ➔ `rag_retrieval_node` ➔ `llm_evaluator_node` ➔ `docs_generator_node` ➔ `persist_node`.
  - Generación automática de documentos de arquitectura y decisiones (ADRs en formato MADR).

- **⚡ Streaming en Tiempo Real (SSE)**:
  - Eventos de Server-Sent Events (`/api/v1/repos/analyze/{job_id}/stream`) para observar el pipeline paso a paso con retroalimentación visual en vivo.

- **📄 Exportación de Informes Ejecutivos en PDF**:
  - Generación automática de informes ejecutivos en PDF (ReportLab) con diagnóstico visual, desglose de los 8 criterios y plan de refactorización priorizado.

- **🔐 Escudo de Seguridad & Redacción de Secretos**:
  - Detección y enmascaramiento (`[REDACTED_*]`) de claves AWS, API keys de OpenAI, tokens de GitHub/GitLab, JWTs y credenciales hardcodeadas antes de enviar código al LLM.

- **🚀 Automatización CI/CD (Webhooks)**:
  - Recepción de eventos `push` y `pull_request` para GitHub y GitLab.
  - Formateador de comentarios enriquecidos en Markdown para Pull Requests con score global, badge de estado y alertas de ciclos.

- **💬 Chat Conversacional RAG**:
  - Asistente inteligente para interrogar al repositorio sobre métricas, decisiones arquitectónicas y sugerencias de mejora con citas a las fuentes.

---

## 🏛️ Arquitectura del Sistema

```mermaid
flowchart TB
    subgraph Triggers["Disparadores de Entrada"]
        UI_Trigger["Panel Web UI (URL manual)"]
        GH_Webhook["GitHub Webhook (Push / PR)"]
        GL_Webhook["GitLab Webhook (Push / MR)"]
        CRON["Scheduler Periódico Nocturno"]
    end

    subgraph Backend["FastAPI Backend (app/)"]
        API["API REST v1 (/repos, /metrics, /findings, /architecture, /chat, /webhooks)"]
        SSE_Stream["Streaming Server-Sent Events (SSE)"]
        PDF_Gen["Generador de Informes PDF (ReportLab)"]
    end

    subgraph AgentsGraph["LangGraph StateGraph"]
        N1["1. clone_node (Git shallow clone aislado)"]
        N2["2. static_analysis_node (AST, CC, MI, Duplicación, Grafo)"]
        N3["3. rag_retrieval_node (Recuperador de Rúbricas)"]
        N4["4. llm_evaluator_node (Evaluación SOLID / Clean Code)"]
        N5["5. docs_generator_node (Generación de ADRs)"]
        N6["6. persist_node (Almacenamiento en DB)"]

        N1 --> N2 --> N3 --> N4 --> N5 --> N6
    end

    subgraph Knowledge["Base de Conocimiento RAG (/knowledge-base)"]
        KB_Docs["9 Criterios Técnicos + 2 Estándares"]
        VectorDB["HybridVectorStore (TF-IDF L2 + Cosine Similarity)"]
    end

    subgraph Security["Escudo de Seguridad"]
        Masker["SecretMasker (Redactor Regex de Credenciales)"]
    end

    subgraph Database["Almacenamiento"]
        DB[("SQLite (Dev) / PostgreSQL 16 (Prod)")]
    end

    subgraph FrontendApp["Frontend Panel de Control (frontend/)"]
        Dashboard["Dashboard de Métricas & Score Global"]
        FindingsUI["Visor de Hallazgos y Sugerencias"]
        ArchUI["Visor de Arquitectura y Ciclos"]
        KnowledgeUI["Lector de Documentos y ADRs"]
        ChatUI["Chat Conversacional RAG"]
    end

    UI_Trigger --> API
    GH_Webhook --> API
    GL_Webhook --> API
    CRON --> API

    API --> SSE_Stream
    API --> PDF_Gen
    API --> AgentsGraph

    N2 --> Masker
    N3 <--> Knowledge
    N6 --> DB

    FrontendApp <--> API
```

---

## 📂 Estructura del Proyecto

```
project_2/
├── backend/                        # Backend API en FastAPI & LangGraph
│   ├── app/
│   │   ├── agents/                 # Nodos del grafo LangGraph, prompts y definición del StateGraph
│   │   ├── analyzers/              # AST parser, CC McCabe, MI Radon, clones, dependencias y SecretMasker
│   │   ├── api/v1/endpoints/       # Endpoints REST (repos, metrics, architecture, chat, webhooks)
│   │   ├── core/                   # Configuración pydantic-settings y conexión de Base de Datos
│   │   ├── models/                 # Modelos ORM SQLAlchemy (Repo, AnalysisRun, Metric, Finding, etc.)
│   │   ├── rag/                    # Loader Markdown, HybridVectorStore y KnowledgeRetriever
│   │   ├── schemas/                # Modelos Pydantic DTOs y AnalysisState de LangGraph
│   │   ├── services/               # Generador de PDF (ReportLab) y calculadora de métricas DORA
│   │   └── workers/                # Scheduler de re-escaneo periódico
│   ├── tests/                      # Suite de 33 pruebas automatizadas (100% passing)
│   ├── Dockerfile                  # Contenedor backend optimizado
│   └── requirements.txt            # Dependencias Python
│
├── frontend/                       # Panel de Control Web en React 18 + Vite
│   ├── src/
│   │   ├── components/             # Navbar, RepoSelector, ScoreGauge, MetricsDashboard, Findings, Chat...
│   │   ├── services/               # Cliente API y conector SSE en vivo
│   │   ├── App.tsx                 # Coordinador principal de tabs y estado
│   │   └── index.css               # Sistema de diseño moderno Glassmorphism
│   ├── Dockerfile                  # Multi-stage build (Node -> Nginx)
│   ├── nginx.conf                  # Configuración Nginx para SPA y proxy SSE
│   └── package.json                # Dependencias Node
│
├── knowledge-base/                 # Base de conocimiento técnica en Markdown
│   ├── criteria/                   # 9 criterios técnicos (solid, cc, maintainability, duplication...)
│   └── team-standards/             # 2 estándares de equipo (naming conventions, layering rules)
│
├── docker-compose.yml              # Stack completo (Backend + Frontend + PostgreSQL 16)
├── .env.example                    # Plantilla de variables de entorno
└── README.md                       # Documentación técnica general
```

---

## 🚀 Guía de Inicio Rápido

### Opción 1: Despliegue con Docker Compose (Recomendado)

1. **Clonar el repositorio y configurar variables de entorno**:
   ```bash
   cp .env.example .env
   # Editar .env y colocar tu OPENAI_API_KEY (opcional para modo RAG completo)
   ```

2. **Levantar todos los servicios**:
   ```bash
   docker compose up --build -d
   ```

3. **Acceder a las aplicaciones**:
   - 💻 **Panel de Control Web**: [http://localhost:3000](http://localhost:3000)
   - 📚 **Documentación Swagger API**: [http://localhost:8000/docs](http://localhost:8000/docs)
   - 🩺 **Health Check**: [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)

---

### Opción 2: Ejecución Local en Desarrollo

#### 1. Backend (FastAPI)
```bash
cd backend
python -m venv .venv

# En Windows:
.venv\Scripts\activate
# En Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

#### 2. Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
El frontend iniciará en [http://localhost:3000](http://localhost:3000) con proxy automático hacia el backend en el puerto 8000.

---

## 🧪 Pruebas Automatizadas

El backend incluye una suite exhaustiva de **33 pruebas unitarias y de integración** con cobertura completa sobre analizadores, base de conocimiento RAG, agentes LangGraph, endpoints REST, generador de PDF, escáner de secretos y webhooks:

```bash
cd backend
.venv\Scripts\pytest -v
```

**Resultado de ejecución:**
```
============================= test session starts =============================
tests/test_agents.py::test_graph_compilation PASSED                      [  3%]
tests/test_agents.py::test_end_to_end_graph_execution PASSED             [  6%]
tests/test_analyzers.py::test_language_detector_ignores_hidden PASSED    [  9%]
tests/test_analyzers.py::test_ast_parser_python_metrics PASSED           [ 12%]
tests/test_analyzers.py::test_duplication_detector PASSED                [ 15%]
tests/test_analyzers.py::test_dependency_graph_cycle_detection PASSED    [ 18%]
tests/test_analyzers.py::test_analyzer_manager_self_analysis PASSED      [ 21%]
tests/test_api.py::test_root_endpoint PASSED                             [ 24%]
tests/test_api.py::test_health_check_endpoint PASSED                     [ 27%]
tests/test_api_endpoints.py::test_repos_crud_and_endpoints PASSED        [ 30%]
tests/test_core.py::test_settings_loaded PASSED                          [ 33%]
tests/test_core.py::test_knowledge_base_files_exist PASSED               [ 36%]
tests/test_core.py::test_database_models_and_relationships PASSED        [ 39%]
tests/test_core.py::test_pydantic_schemas_and_state PASSED               [ 42%]
tests/test_dora_metrics.py::test_change_failure_rate_elite PASSED        [ 45%]
tests/test_dora_metrics.py::test_change_failure_rate_critical PASSED     [ 48%]
tests/test_dora_metrics.py::test_change_failure_rate_zero_deployments PASSED [ 51%]
tests/test_dora_metrics.py::test_defect_density_excellent PASSED         [ 54%]
tests/test_dora_metrics.py::test_defect_density_critical PASSED          [ 57%]
tests/test_pdf_report.py::test_pdf_generator_creates_valid_pdf PASSED    [ 60%]
tests/test_pdf_report.py::test_pdf_endpoint_download PASSED              [ 63%]
tests/test_rag.py::test_knowledge_loader_extracts_chunks PASSED          [ 66%]
tests/test_rag.py::test_vector_store_similarity_search PASSED            [ 69%]
tests/test_rag.py::test_retriever_retrieve_rubric PASSED                 [ 72%]
tests/test_rag.py::test_retriever_general_chat_search PASSED             [ 75%]
tests/test_webhooks_and_security.py::test_secret_masker_redacts_aws_key PASSED [ 78%]
tests/test_webhooks_and_security.py::test_secret_masker_redacts_openai_key PASSED [ 81%]
tests/test_webhooks_and_security.py::test_secret_masker_redacts_github_token PASSED [ 84%]
tests/test_webhooks_and_security.py::test_secret_masker_clean_code_unchanged PASSED [ 87%]
tests/test_webhooks_and_security.py::test_pr_comment_formatter_healthy_repo PASSED [ 90%]
tests/test_webhooks_and_security.py::test_pr_comment_formatter_critical_repo_with_cycles PASSED [ 93%]
tests/test_webhooks_and_security.py::test_github_webhook_push_event PASSED [ 96%]
tests/test_webhooks_and_security.py::test_gitlab_webhook_push_event PASSED [100%]

============================= 33 passed in 16.60s =============================
```

---

## 📡 Referencia de Endpoints API

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/api/v1/health` | Estado del sistema, conexión a DB y base RAG |
| `POST` | `/api/v1/repos/` | Conectar y registrar un nuevo repositorio |
| `GET` | `/api/v1/repos/` | Listar todos los repositorios registrados |
| `GET` | `/api/v1/repos/{repo_id}` | Obtener detalle de un repositorio |
| `POST` | `/api/v1/repos/analyze` | Disparar pipeline de análisis en background |
| `GET` | `/api/v1/repos/analyze/{job_id}/stream` | **Server-Sent Events (SSE)** con progreso en vivo |
| `GET` | `/api/v1/repos/{repo_id}/metrics` | Últimas métricas del repositorio y score global |
| `GET` | `/api/v1/repos/{repo_id}/metrics/history` | Historial temporal de scores para tendencias |
| `GET` | `/api/v1/repos/{repo_id}/findings` | Hallazgos filtrables por severidad y criterio |
| `GET` | `/api/v1/repos/{repo_id}/architecture` | Grafo de dependencias y ciclos circulares |
| `GET` | `/api/v1/repos/{repo_id}/knowledge` | Documentos vivos y ADRs autogenerados |
| `POST` | `/api/v1/repos/{repo_id}/chat` | **Chat RAG** sobre el código y decisiones |
| `GET` | `/api/v1/repos/{repo_id}/report/pdf` | **Descargar Informe Completo en PDF** |
| `POST` | `/api/v1/webhooks/github` | Webhook para eventos `push` y `pull_request` de GitHub |
| `POST` | `/api/v1/webhooks/gitlab` | Webhook para eventos `Push Hook` y `Merge Request` de GitLab |

---

## ⚙️ Variables de Entorno

Configura estas variables en tu archivo `.env`:

| Variable | Tipo | Predeterminado | Descripción |
|---|---|---|---|
| `DATABASE_URL` | String | `sqlite:///./codesentinel.db` | Cadena de conexión SQLAlchemy (SQLite o PostgreSQL) |
| `OPENAI_API_KEY` | String | `""` | Clave API de OpenAI para evaluaciones LLM y Chat |
| `OPENAI_MODEL` | String | `gpt-4o-mini` | Modelo LLM a utilizar para evaluaciones y ADRs |
| `SECRET_KEY` | String | `local-secret-key` | Clave para firmado de sesiones y tokens |
| `KNOWLEDGE_BASE_PATH` | String | `../knowledge-base` | Ruta al directorio con criterios y estándares |
| `HOST` | String | `0.0.0.0` | Host de escucha del servidor FastAPI |
| `PORT` | Integer | `8000` | Puerto del servidor FastAPI |

---

## 📄 Licencia

Este proyecto está bajo la Licencia [MIT](LICENSE).

---

<div align="center">
  <sub>Desarrollado con ❤️ para auditoría continua de código y arquitecturas de software de alta calidad.</sub>
</div>
