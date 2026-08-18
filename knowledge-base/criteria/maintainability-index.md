# Criterio: Índice de Mantenibilidad (Maintainability Index - MI)

**Identificador:** `maintainability_index`  
**Tipo:** `metric_threshold`  
**Categoría:** Calidad Estática de Código  
**Versión:** 1.0  

---

## 1. Definición y Propósito
El **Índice de Mantenibilidad (MI)** es una métrica compuesta que mide la facilidad con la que el código fuente puede ser entendido, modificado, corregido o extendido sin introducir defectos.

Un índice de mantenibilidad alto indica un código modular, comprensible y con bajo esfuerzo cognitivo para su evolución. Un índice bajo señala código espagueti, altamente acoplado o con excesiva complejidad.

---

## 2. Fórmula de Cálculo
La fórmula estándar de la industria (adaptada por el Software Engineering Institute / Microsoft y herramientas como `radon`):

$$\text{MI} = \max\left(0, \frac{171 - 5.2 \times \ln(V) - 0.23 \times G - 16.2 \times \ln(\text{LOC}) + 50 \times \sin\left(\sqrt{2.4 \times C}\right)}{171} \times 100\right)$$

Donde:
- **$V$**: Volumen de Halstead (basado en número de operadores y operandos únicos y totales).
- **$G$**: Complejidad Ciclomática de McCabe acumulada.
- **$\text{LOC}$**: Líneas de código ejecutables (Source Lines of Code).
- **$C$**: Porcentaje de líneas de comentarios (0 a 1).

Para lenguajes sin soporte de Halstead directo, se utiliza la aproximación normalizada sobre AST:
$$\text{MI}_{\text{AST}} = 100 - (0.4 \times G + 0.3 \times \text{LOC}_{\text{func}} + 0.3 \times \text{Profundidad}_{\text{max}} \times 10)$$

---

## 3. Umbrales de Calidad y Clasificación

| Rango de MI | Calificación | Severidad de Alerta | Acción Requerida |
|---|---|---|---|
| **≥ 65** | **Alta Mantenibilidad (Verde)** | `INFO` | Código en buen estado. No requiere intervención inmediata. |
| **40 – 64** | **Mantenibilidad Moderada (Amarillo)** | `WARNING` | Código con riesgo de degradación. Revisar en el siguiente sprint de refactor. |
| **< 40** | **Mantenibilidad Crítica (Rojo)** | `CRITICAL` | Deuda técnica alta. Requiere refactorización obligatoria antes de mergear PR. |

---

## 4. Causas Comunes de Bajo Índice de Mantenibilidad
1. **Métodos Dios ("God Methods"):** Funciones con más de 60-80 líneas que realizan múltiples tareas.
2. **Anidamiento Excesivo:** Bloques `if`/`for`/`try` anidados a más de 3 o 4 niveles.
3. **Alto Acoplamiento:** Funciones con demasiados parámetros (> 4) y dependencias directas.
4. **Ausencia de Abstracción:** Lógica de negocio mezclada con llamadas a base de datos, parseo y formato.

---

## 5. Estrategias de Corrección y Refactorización
- **Extract Method (Extraer Método):** Dividir funciones largas en métodos pequeños y descriptivos (≤ 20 líneas).
- **Replace Nested Conditionals with Guard Clauses:** Reemplazar `if-else` profundos por cláusulas de guarda tempranas (`return` temprano).
- **Introduce Parameter Object:** Agrupar listas largas de parámetros en objetos o DTOs tipados.
- **Decompose Conditional:** Extraer condiciones booleanas complejas a métodos semánticos con nombres que expliquen la intención.
