FROM python:3.12-slim

WORKDIR /app

# Dependencias del sistema para git clone y compilación
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Dependencias de Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código fuente del backend
COPY . .

# Crear directorio para repositorios temporales
RUN mkdir -p /tmp/codesentinel

# Usuario no root por seguridad
RUN addgroup --system sentinel && adduser --system --group sentinel
RUN chown -R sentinel:sentinel /app /tmp/codesentinel
USER sentinel

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
