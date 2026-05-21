# Dockerfile de BarberApp
# Construye la imagen del backend en Python 3.12,
# prepara dependencias, copia código y arranca Uvicorn.
# Python 3.12 slim — imagen ligera basada en Debian
FROM python:3.12-slim

# Directorio de trabajo dentro del contenedor
WORKDIR /app

# Evitar archivos .pyc y logs buffereados (mejora logs en Docker)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DB_PATH=/app/data/barberapp.db

# Copiar requirements PRIMERO para aprovechar el cache de capas Docker.
# Si solo cambia el código y no las dependencias, este paso no se repite.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código fuente
COPY . .

# Crear la carpeta data para montar el volumen de SQLite
RUN mkdir -p /app/data

# Puerto que expone el contenedor
EXPOSE 8000

# Uvicorn en modo producción:
#   --host 0.0.0.0  → escucha en todas las interfaces (obligatorio en Docker)
#   --port 8000     → puerto interno del contenedor
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
