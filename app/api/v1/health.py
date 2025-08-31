# app/api/v1/health.py
"""
Health-Check und Monitoring Endpunkte

Dieses Modul implementiert API-Endpunkte zur Überprüfung des Anwendungszustands
und der Datenbankverbindung. Die Endpunkte ermöglichen ein einfaches Monitoring
der Service-Verfügbarkeit.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import SessionLocal

# Erstelle einen API-Router für Health-Check Endpunkte
router = APIRouter(tags=["health"])

def get_db() -> Session:
    """
    Dependency, die eine neue Datenbank-Session für die Anfrage bereitstellt.
    
    Yields:
        Session: SQLAlchemy Datenbank-Session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/health", summary="Einfacher Anwendungs-Health-Check")
def health_check() -> dict:
    """
    Führt einen einfachen Health-Check der Anwendung durch.
    
    Returns:
        dict: Statusmeldung mit Anwendungsstatus
    """
    return {"status": "OK"}

@router.get("/health/db", summary="Datenbank-Health-Check")
def db_health_check(db: Session = Depends(get_db)) -> dict:
    """
    Überprüft die Verbindung zur Datenbank durch Ausführen einer Testabfrage.
    
    Args:
        db: Datenbank-Session (via Dependency Injection)
    
    Returns:
        dict: Statusmeldung mit Datenbankstatus
        
    Raises:
        HTTPException: 500-Fehler bei Verbindungsproblemen zur Datenbank
    """
    try:
        # Führe eine einfache Abfrage aus, um die DB-Verbindung zu testen
        result = db.execute(text("SELECT 1"))
        if result.scalar() == 1:
            return {"database": "OK"}
    except Exception as e:
        error_msg = f"Datenbankverbindung fehlgeschlagen: {str(e)}"
        raise HTTPException(
            status_code=500,
            detail=error_msg
        ) from e