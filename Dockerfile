# Dockerfile für das persönliche Second Brain
FROM python:3.12-slim

WORKDIR /app

# Nur requirements zuerst kopieren -> Docker-Layer-Caching nutzt das beim
# Neubau, wenn sich nur Code aber keine Abhängigkeiten ändern
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Restliches Projekt kopieren (agent/, backend/, data/-Struktur)
COPY backend/ backend/
COPY agent/ agent/
COPY data/ data/

# data/ muss beschreibbar sein (Notizen, Wiki-Seiten, SQLite-DB werden
# zur Laufzeit hineingeschrieben) - relevant falls spaeter mit
# nicht-root User gearbeitet wird
RUN mkdir -p data/raw data/wiki data/archive

EXPOSE 8000

WORKDIR /app/backend
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
