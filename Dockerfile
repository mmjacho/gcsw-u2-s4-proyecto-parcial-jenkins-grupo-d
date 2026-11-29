# Imagen de despliegue de la aplicación (usada en la etapa Deploy del pipeline).
FROM python:3.12-slim

WORKDIR /app

# Se instalan primero las dependencias para aprovechar la caché de capas de Docker.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

ENV PORT=5000
EXPOSE 5000

CMD ["python", "-m", "src.app"]
