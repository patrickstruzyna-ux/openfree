# Verwende offizielles Python Slim-Basis-Image für reduzierte Größe und Sicherheit
FROM python:3.11-slim

# Setze Umgebungsvariablen
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Installiere Systemabhängigkeiten und Bereinige Cache
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Erstelle und wechsle zum App-Verzeichnis
WORKDIR /app

# Kopiere Abhängigkeiten zuerst für optimierte Layer-Caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Kopiere gesamten Anwendungscode
COPY . .

# Erstelle dedizierten Benutzer für verbesserte Sicherheit
RUN adduser --disabled-password --gecos '' appuser && \
    chown -R appuser:appuser /app
USER appuser

# Exponiere App-Port (Standard für viele Python-Web-Apps)
EXPOSE 8000

# Definiere Startbefehl für die App
CMD ["python", "app.py"]