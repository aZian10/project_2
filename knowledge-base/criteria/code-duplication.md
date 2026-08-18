# Criterio: Duplicación de Código (Code Duplication)

**Identificador:** `code_duplication`  
**Tipo:** `metric_threshold`  
**Categoría:** Calidad Estática de Código / DRY  
**Versión:** 1.0  

---

## 1. Definición y Tipos de Clones
La **Duplicación de Código** ocurre cuando fragmentos idénticos o estructuralmente equivalentes de código existen en múltiples lugares dentro de un repositorio.

Viola el principio **DRY (Don't Repeat Yourself)** y aumenta exponencialmente el costo de mantenimiento, ya que cualquier corrección de bug o cambio de lógica debe replicarse en cada clon.

### Taxonomía de Clones de Código:
1. **Tipo 1 (Clones Idénticos):** Fragmentos de código exactamente iguales excepto por espacios en blanco, tabulaciones y comentarios.
2. **Tipo 2 (Clones Parametrizados / Sintácticos):** Fragmentos estructural y sintácticamente idénticos donde solo varían nombres de identificadores, tipos, variables o valores literales.
3. **Tipo 3 (Clones Casi Idénticos / Modificados):** Fragmentos similares que comparten la misma estructura pero contienen pequeñas adiciones, modificaciones o eliminaciones de sentencias.
4. **Tipo 4 (Clones Semánticos):** Fragmentos que realizan exactamente la misma función lógica utilizando sintaxis o algoritmos completamente distintos.

---

## 2. Detección Mediante Hashing de Subárboles AST
El sistema analiza los subárboles sintácticos normalizados generados por Tree-sitter:
- Se reemplazan identificadores y literales por tokens genéricos (`$ID`, `$LIT`).
- Se calcula un hash rolling (ej. Rabin-Karp) sobre secuencias de nodos AST de longitud mínima (ej. $\ge 15$ tokens o $\ge 6$ líneas).
- Se detectan coincidencias en tablas de símbolos transversales del proyecto.

---

## 3. Umbrales del Proyecto

$$\% \text{ Duplicación} = \left( \frac{\text{Líneas en Bloques Duplicados}}{\text{Total de Líneas de Código (SLOC)}} \right) \times 100$$

| Porcentaje de Duplicación | Nivel de Aceptabilidad | Severidad | Acción Requerida |
|---|---|---|---|
| **< 3%** | **Excelente (Verde)** | `INFO` | Nivel óptimo de reusabilidad. |
| **3% – 5%** | **Aceptable (Verde claro)** | `INFO` | Dentro de los límites tolerables. |
| **5% – 10%** | **Moderada (Amarillo)** | `WARNING` | Requiere revisión. Identificar utilitarios comunes no abstraídos. |
| **> 10%** | **Crítica (Rojo)** | `HIGH` / `CRITICAL` | Violación severa de DRY. Deuda técnica crítica. |

---

## 4. Técnicas de Refactorización para Eliminar Duplicación
- **Extract Function / Helper:** Extraer la lógica común a una función reutilizable en un módulo de utilidades o servicios.
- **Template Method Pattern:** Cuando dos clases comparten el mismo algoritmo con variaciones menores en ciertos pasos.
- **Strategy Pattern:** Inyectar el comportamiento variable en lugar de duplicar la estructura de control.
- **Composición y Mixins:** Compartir funcionalidades entre módulos sin recurrir a herencia rígida.
