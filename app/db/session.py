# app/db/session.py
"""
Datenbank-Session-Management mit SQLAlchemy

Dieses Modul stellt die notwendigen Komponenten für den Datenbankzugriff bereit:
- Datenbank-Engine-Konfiguration
- Session-Factory für Datenbanktransaktionen
- Deklarative Basisklasse für ORM-Modelle
- Abhängigkeitsinjektion für Request-spezifische Sessions

Konfiguration:
Die Datenbank-URL wird aus der Umgebungsvariable DATABASE_URL gelesen.
Falls nicht gesetzt, wird eine SQLite-In-Memory-Datenbank als Fallback verwendet.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Datenbank-URL aus Umgebungsvariable lesen oder In-Memory SQLite als Fallback
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///:memory:")

# Datenbank-Engine erstellen
# Für SQLite wird check_same_thread deaktiviert, um Kompatibilität mit FastAPI zu gewährleisten
engine_args = {}
if DATABASE_URL.startswith("sqlite"):
    engine_args["connect_args"] = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    **engine_args,
    pool_pre_ping=True,  # Prüft Verbindung vor Nutzung
    echo=False,          # SQL-Logging (für Debugging aktivieren)
)

# Session-Factory konfigurieren
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Deklarative Basisklasse für ORM-Modelle
Base = declarative_base()

def get_db_session():
    """
    Generator für dependency injection von Datenbank-Sessions
    
    Verwendung in FastAPI-Endpunkten:
    @app.get("/items")
    def read_items(db: Session = Depends(get_db_session)):
        ...
    
    Stellt sicher, dass die Session nach Abschluss des Requests ordnungsgemäß geschlossen wird.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()