# Criterio: Principios SOLID de Diseño Orientado a Objetos

**Identificador:** `solid_principles`  
**Tipo:** `qualitative_rubric`  
**Categoría:** Arquitectura y Diseño de Software  
**Versión:** 1.0  

---

## 1. Visión General
Los principios SOLID (Robert C. Martin) son cinco directrices fundamentales para diseñar software desacoplado, mantenible, extensible y testeable.

El Agente Evaluador RAG compara las clases, módulos y funciones analizados contra las reglas y contraejemplos descritos en este documento para emitir hallazgos estructurados (`findings`).

---

## 2. Los Cinco Principios

### 2.1 Single Responsibility Principle (SRP) - Responsabilidad Única
> *"Una clase debe tener una, y solo una, razón para cambiar."*

#### Reglas de Evaluación:
- Una clase/módulo no debe mezclar persistencia (SQL/ORM), lógica de negocio, validación y renderizado/formato.
- Señales de violación: clases con nombres ambiguos (`Manager`, `Handler`, `Processor` con 1000+ líneas), métodos con efectos colaterales fuera de su alcance semántico.

#### Ejemplo de Violación:
```python
# ❌ Violación SRP: Mezcla persistencia, email y lógica de negocio
class UserService:
    def register_user(self, email: str, password: str):
        # 1. Validación
        if "@" not in email:
            raise ValueError("Email inválido")
        # 2. Persistencia
        db.execute("INSERT INTO users VALUES (?, ?)", email, hash_password(password))
        # 3. Notificación externa
        smtp = smtplib.SMTP("smtp.server.com")
        smtp.sendmail("welcome@app.com", email, "Bienvenido!")
```

#### Solución Refactorizada:
```python
# ✅ Cumplimiento SRP: Clases especializadas con una única responsabilidad
class UserValidator:
    def validate(self, email: str, password: str): ...

class UserRepository:
    def save(self, user: User): ...

class NotificationService:
    def send_welcome_email(self, email: str): ...

class UserRegistrationUseCase:
    def __init__(self, validator: UserValidator, repo: UserRepository, notifier: NotificationService):
        self.validator = validator
        self.repo = repo
        self.notifier = notifier

    def execute(self, email: str, password: str):
        self.validator.validate(email, password)
        user = User(email=email, password=hash_password(password))
        self.repo.save(user)
        self.notifier.send_welcome_email(email)
```

---

### 2.2 Open/Closed Principle (OCP) - Abierto / Cerrado
> *"Las entidades de software deben estar abiertas para la extensión, pero cerradas para la modificación."*

#### Reglas de Evaluación:
- Agregar una nueva funcionalidad (ej. un nuevo tipo de descuento, pasarela de pago o formato de exportación) no debe requerir modificar sentencias `if/elif` o `switch` en el código existente.
- Señales de violación: `switch(type)` o cadenas largas de `isinstance` donde cada nuevo tipo exige modificar el método central.

#### Ejemplo de Violación:
```python
# ❌ Violación OCP: Agregar PayPal requiere modificar el método pay()
class PaymentProcessor:
    def pay(self, amount: float, method: str):
        if method == "credit_card":
            # procesar tarjeta
            pass
        elif method == "paypal":
            # procesar paypal
            pass
```

#### Solución Refactorizada:
```python
# ✅ Cumplimiento OCP: Extensión mediante polimorfismo o interfaces
from abc import ABC, abstractmethod

class PaymentGateway(ABC):
    @abstractmethod
    def process(self, amount: float): ...

class CreditCardGateway(PaymentGateway):
    def process(self, amount: float): ...

class PayPalGateway(PaymentGateway):
    def process(self, amount: float): ...

class PaymentProcessor:
    def __init__(self, gateway: PaymentGateway):
        self.gateway = gateway

    def pay(self, amount: float):
        self.gateway.process(amount)
```

---

### 2.3 Liskov Substitution Principle (LSP) - Sustitución de Liskov
> *"Los subtipos deben ser sustituibles por sus tipos base sin alterar el comportamiento esperado del programa."*

#### Reglas de Evaluación:
- Una subclase no debe lanzar excepciones no contempladas en el contrato del padre (ej. `raise NotImplementedError`).
- Las precondiciones no pueden reforzarse en una subclase; las postcondiciones no pueden debilitarse.
- Una subclase no debe alterar el valor de retorno esperado o vaciar métodos requeridos.

---

### 2.4 Interface Segregation Principle (ISP) - Segregación de Interfaces
> *"Los clientes no deben ser forzados a depender de interfaces que no utilizan."*

#### Reglas de Evaluación:
- Preferir múltiples interfaces o protocolos pequeños y específicos a una sola interfaz monolítica ("Fat Interface").
- Señales de violación: Clases que implementan interfaces donde dejan la mitad de los métodos vacíos o con `pass`.

---

### 2.5 Dependency Inversion Principle (DIP) - Inversión de Dependencias
> *"Los módulos de alto nivel no deben depender de módulos de bajo nivel. Ambos deben depender de abstracciones. Las abstracciones no deben depender de los detalles; los detalles deben depender de las abstracciones."*

#### Reglas de Evaluación:
- Evitar instanciar dependencias concretas directamente en constructores (`self.db = PostgresDB()`).
- Utilizar Inyección de Dependencias (Dependency Injection) mediante constructor o inyector de contexto.

---

## 3. Matriz de Severidad para Violaciones SOLID

| Principio | Severidad por Defecto | Justificación |
|---|---|---|
| **SRP** | `HIGH` | Causa principal de código monolítico y bugs en cascada al modificar lógica. |
| **OCP** | `MEDIUM` | Dificulta la escalabilidad y extensibilidad futura. |
| **LSP** | `CRITICAL` | Provoca fallos en tiempo de ejecución inesperados y destruye el polimorfismo. |
| **ISP** | `MEDIUM` | Provoca dependencias fantasma y acoplamiento innecesario. |
| **DIP** | `HIGH` | Impide la testabilidad mediante mocks e impide desacoplar infraestructura. |
