# Criterio: Estándares de Código Limpio (Clean Code)

**Identificador:** `clean_code`  
**Tipo:** `qualitative_rubric`  
**Categoría:** Legibilidad y Buenas Prácticas  
**Versión:** 1.0  

---

## 1. Fundamentos de Clean Code
El código limpio se caracteriza por ser legible, directo, conciso y autoexplicativo. Según Martin Fowler: *"Cualquier idiota puede escribir código que un ordenador entienda. Los buenos programadores escriben código que los humanos pueden entender."*

El LLM utiliza esta rúbrica para evaluar el estilo, la claridad y la higiene del código fuente analizado.

---

## 2. Reglas Principales de Evaluación

### 2.1 Nombres con Intención Clara (Meaningful Names)
- **Regla:** Nombres de variables, funciones y clases deben responder: ¿por qué existe?, ¿qué hace? y ¿cómo se usa?
- **Antipatrón:** Nombres genéricos (`data`, `temp`, `res`, `obj`, `do_stuff`, `handle`), abreviaturas crípticas (`usr_ctx_mgr_fn`) o variables de una sola letra fuera de bucles matemáticos elementales.
- **Funciones y Métodos:** Deben comenzar con un verbo en infinitivo o imperativo (`calculate_tax`, `find_user_by_id`, `send_notification`).
- **Clases:** Sustantivos descriptivos (`InvoiceGenerator`, `PaymentGateway`, `CustomerProfile`).

### 2.2 Funciones Pequeñas y de Nivel de Abstracción Único (SLAP)
- **Tamaño:** Las funciones deben tener idealmente menos de 20 líneas de código y raramente superar 40 líneas.
- **Un Solo Nivel de Abstracción:** Una función no debe mezclar lógica de alto nivel (orquestación) con detalles de bajo nivel (manipulación de strings o regex directas).
- **Argumentos de Función:** Lo ideal son 0 (niládico), 1 (monádico) o 2 (diádico). Si una función requiere 4 o más argumentos, deben agruparse en un objeto DTO/Dataclass.

### 2.3 Sin Efectos Secundarios Ocultos (No Side Effects)
- **Regla:** Una función debe hacer solo lo que su nombre promete sin modificar silenciosamente variables globales, argumentos de entrada mutables o el estado del sistema a espaldas del llamador.

### 2.4 Manejo de Errores Limpio
- **Preferir Excepciones a Códigos de Error:** No retornar códigos `-1`, `False` o `None` para indicar fallos operacionales cuando una excepción específica transmite mejor el contexto del error.
- **No ignorar excepciones silenciosamente:**
  ```python
  # ❌ Antipatrón: Catch silencioso
  try:
      do_something()
  except Exception:
      pass  # Nunca ignorar errores sin registrar log o re-lanzar
  ```

### 2.5 Comentarios Clarificadores vs. Comentarios Ruido
- **Regla:** El código debe explicarse a sí mismo. Un buen código es su propia mejor documentación.
- **Comentarios obsoletos o redundantes:** Eliminar comentarios que solo repiten lo que hace la línea de código adyacente (`# incrementa i en 1: i += 1`) o código comentado ("muerto") sin usar.

---

## 3. Umbrales y Clasificación de Severidad

| Hallazgo | Severidad | Acción Sugerida |
|---|---|---|
| Excepción silenciada (`except: pass`) | `HIGH` | Agregar logging estructurado o propagar excepción tipada. |
| Función con > 50 líneas y múltiples niveles de abstracción | `MEDIUM` | Aplicar *Extract Method*. |
| Función con > 4 argumentos posicionales primitivos | `LOW` | Agrupar parámetros en Dataclass / Pydantic Model. |
| Nombres crípticos o no semánticos en variables clave | `LOW` | Renombrar con intención descriptiva. |
| Bloques de código muerto/comentado | `LOW` | Eliminar (el historial de Git preserva el pasado). |
