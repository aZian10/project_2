# Criterio: Complejidad Ciclomática (Cyclomatic Complexity - CC)

**Identificador:** `cyclomatic_complexity`  
**Tipo:** `metric_threshold`  
**Categoría:** Calidad Estática de Código / Estructura  
**Versión:** 1.0  

---

## 1. Definición y Fundamento
La **Complejidad Ciclomática (CC)**, desarrollada por Thomas J. McCabe (1976), mide el número de caminos independientes de ejecución lineal a través del código fuente de un programa o función.

Representa el número mínimo de casos de prueba necesarios para ejecutar cada sentencia al menos una vez (100% statement coverage).

---

## 2. Regla de Cálculo en Árbol de Sintaxis Abstracta (AST)
Dado el grafo de flujo de control $G = (V, E)$ donde $V$ son los vértices (bloques básicos) y $E$ las aristas (transferencias de control), o basado en nodos de decisión en el AST:

$$CC = 1 + \sum (\text{Nodos de Decisión})$$

### Elementos que incrementan la Complejidad (+1 por cada uno):
- Sentencias condicionales: `if`, `elif`, `else if`, `case` / `when`.
- Bucles: `for`, `while`, `do-while`, comprensiones con filtro (`[x for x in list if condition]`).
- Operadores lógicos en condiciones: `&&` / `and`, `||` / `or`, operador ternario `? :`.
- Manejo de excepciones: `except` / `catch`.
- Cláusulas de salto condicional: `break`, `continue` (en ciertos analizadores).

---

## 3. Umbrales de Complejidad por Función/Método

| Complejidad Ciclomática ($CC$) | Nivel de Riesgo | Severidad | Evaluación y Acción |
|---|---|---|---|
| **1 – 10** | **Bajo Riesgo (Verde)** | `INFO` | Función simple, bien estructurada, fácil de testear y mantener. |
| **11 – 20** | **Riesgo Moderado (Amarillo)** | `WARNING` | Función medianamente compleja. Considerar refactorizar si cambia con frecuencia. |
| **21 – 50** | **Alto Riesgo (Naranja)** | `HIGH` | Código complejo y difícil de testear completamente. Refactorización recomendada. |
| **> 50** | **Riesgo Intolerable (Rojo)** | `CRITICAL` | Función incontrolable. Casi imposible de probar de forma exhaustiva; alta probabilidad de bugs latentes. |

---

## 4. Ejemplos de Violación y Refactorización

### ❌ Violación: Función con alta complejidad ciclomática ($CC = 12$)
```python
def calculate_shipping(order):
    cost = 0
    if order.is_international:
        if order.weight > 10:
            cost += 50
        elif order.weight > 5:
            cost += 30
        else:
            cost += 15
        if order.is_express and order.destination_zone == "A":
            cost += 25
        elif order.is_express and order.destination_zone == "B":
            cost += 35
    else:
        if order.weight > 10:
            cost += 20
        else:
            cost += 10
        if order.is_express:
            cost += 15
    return cost
```

### ✅ Solución Refactorizada: Estrategia y Polimorfismo ($CC \le 3$ por función)
```python
class ShippingStrategy:
    def calculate(self, order) -> float:
        raise NotImplementedError

class InternationalShipping(ShippingStrategy):
    BASE_RATES = [(10, 50), (5, 30), (0, 15)]
    EXPRESS_ZONES = {"A": 25, "B": 35}

    def calculate(self, order) -> float:
        cost = next(rate for weight, rate in self.BASE_RATES if order.weight > weight)
        if order.is_express:
            cost += self.EXPRESS_ZONES.get(order.destination_zone, 20)
        return cost

class DomesticShipping(ShippingStrategy):
    def calculate(self, order) -> float:
        cost = 20 if order.weight > 10 else 10
        return cost + (15 if order.is_express else 0)
```
