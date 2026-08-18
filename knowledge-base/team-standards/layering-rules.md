# Estándar de Equipo: Reglas de Arquitectura por Capas (Layering Rules)

**Identificador:** `layering_rules`  
**Tipo:** `team_standard`  
**Categoría:** Arquitectura y Modularidad  
**Versión:** 1.0  

---

## 1. Estructura de Capas de la Aplicación

```
backend/app/
├── api/            # Capa Externa: Controladores, Rutas REST, Endpoints SSE
├── core/           # Configuración transversal, DB Engine, Seguridad
├── models/         # Modelos de Dominio y Persistencia (ORM)
├── schemas/        # DTOs, Contratos de API y Estado de Agentes (Pydantic/TypedDict)
├── analyzers/      # Motor Universal de Parsing (Tree-sitter) y Métricas Estáticas
├── rag/            # Base Vectorial, Indexación y Recuperación de Conocimiento
├── agents/         # Grafo de Orquestación LangGraph y Nodos de Agentes
└── workers/        # Tareas Asíncronas en Cola (Celery / Background Tasks)
```

---

## 2. Matriz de Dependencias Permitidas

| Módulo Origen | Módulos Permitidos de Importar | Prohibido Importar |
|---|---|---|
| `models` | `core` (tipos base) | `api`, `agents`, `analyzers`, `workers` |
| `schemas` | `models` (para validación/from_attributes), `core` | `api`, `agents`, `workers` |
| `analyzers` | `schemas`, `core` | `api`, `agents`, `workers` |
| `rag` | `schemas`, `models`, `core` | `api`, `agents` |
| `agents` | `schemas`, `models`, `analyzers`, `rag`, `core` | `api` |
| `api` | `schemas`, `models`, `agents`, `core`, `workers` | *Sin restricciones descendentes* |

---

## 3. Principio de Aislamiento de Ejecución
- Los analizadores estáticos y el motor Tree-sitter jamás deben invocar comandos de ejecución arbitraria sobre el código inspeccionado.
- El análisis opera exclusivamente sobre el árbol de sintaxis abstracta (AST) y lectura de archivos de solo lectura.
