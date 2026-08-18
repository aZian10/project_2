# Criterio: Directrices de Arquitectura y Dependencias (Architecture Guidelines)

**Identificador:** `architecture_guidelines`  
**Tipo:** `structural_rubric`  
**Categoría:** Arquitectura de Software y Modularidad  
**Versión:** 1.0  

---

## 1. Objetivos del Análisis Arquitectónico
El análisis de arquitectura evalúa la estructura de módulos, la dirección de las dependencias y la salud del grafo de componentes de la aplicación.

Permite detectar deuda técnica invisible que no se aprecia a nivel de línea o función individual, como acoplamiento cruzado o ciclos de importación.

---

## 2. Reglas Arquitectónicas Fundamentales

### 2.1 Regla de Dependencia en Capas (Clean / Hexagonal Architecture)
Las dependencias en el código deben apuntar siempre hacia adentro, desde las capas externas (infraestructura, controladores, frameworks) hacia las capas internas (dominio, reglas de negocio, casos de uso).

```mermaid
graph TD
    UI[Controladores / API / Web] --> UseCases[Casos de Uso / Servicios de Aplicación]
    UseCases --> Domain[Entidades de Dominio / Lógica Core]
    Infra[Infraestructura: DB, APIs externas] --> Domain
    Infra --> UseCases
```

- **Prohibición Estricta:** El módulo de `Domain` **nunca** debe importar módulos de `Infrastructure`, `Controllers` o frameworks externos de BD/Web.

### 2.2 Prohibición de Dependencias Circulares (Acyclic Dependencies Principle - ADP)
- El grafo de dependencias entre paquetes/módulos debe ser un **Grafo Acíclico Dirigido (DAG)**.
- Una dependencia circular (Módulo A importa B, y B directa o indirectamente importa A) destruye la modularidad, impide el testing aislado y genera problemas de importación en tiempo de ejecución.

### 2.3 Respeto a las Fronteras de Módulos
- El acceso entre submódulos debe realizarse a través de contratos públicos (interfaces / `__all__` / fachadas) y no mediante acceso a archivos o funciones privadas internas del módulo vecino.

---

## 3. Detección y Clasificación de Violaciones

| Tipo de Violación Arquitectónica | Severidad | Acción Requerida |
|---|---|---|
| **Dependencia Circular Directa o Indirecta** | `CRITICAL` | Romper el ciclo aplicando Inversión de Dependencias (DIP) o extrayendo un tipo compartido. |
| **Violación de Capa (Dominio importa Infraestructura)** | `HIGH` | Definir una interfaz en Dominio e implementarla en Infraestructura (Repository Pattern). |
| **Monolito de Paquete (Fan-out excesivo > 15)** | `MEDIUM` | Dividir el paquete en submódulos especializados. |
| **Acoplamiento Eferente / Aferente Desbalanceado** | `MEDIUM` | Modularizar responsabilidades. |
