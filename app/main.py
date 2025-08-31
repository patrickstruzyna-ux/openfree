#!/usr/bin/env python3
"""
FastAPI-Anwendung mit HTTP-Endpunkten und Prometheus-Metrikexport
"""

from fastapi import FastAPI, status
from prometheus_fastapi_instrumentator import Instrumentator

# FastAPI-Instanz erstellen
app = FastAPI(
    title="Main Application",
    description="Hauptanwendung mit HTTP-Endpunkten und Metriken",
    version="1.0.0",
)

# Prometheus Instrumentator für Metrik-Sammlung konfigurieren
instrumentator = Instrumentator(
    should_group_status_codes=True,
    should_ignore_untemplated=True,
    should_respect_env_var=True,
    excluded_handlers=["/metrics"],
)
instrumentator.instrument(app).expose(app)


@app.get(
    "/health",
    status_code=status.HTTP_200_OK,
    summary="Anwendungsstatus prüfen",
    tags=["Monitoring"]
)
async def health_check() -> dict:
    """
    Health Check Endpunkt
    
    Gibt den aktuellen Status der Anwendung zurück.
    
    Returns:
        dict: Statusmeldung mit Betriebsstatus
    """
    return {"status": "OK"}


@app.get(
    "/items/{item_id}",
    summary="Artikelinformation abrufen",
    tags=["Artikelverwaltung"],
    responses={
        200: {"description": "Artikel erfolgreich abgerufen"},
        404: {"description": "Artikel nicht gefunden"}
    }
)
async def read_item(item_id: int, query_param: str = None) -> dict:
    """
    Artikelendpunkt zum Abrufen von Artikelinformationen

    Args:
        item_id: Eindeutige Artikel-ID (integer)
        query_param: Optionaler Abfrageparameter (string)

    Returns:
        dict: Artikelinformationen mit ID und optionalem Parameter
    """
    return {
        "item_id": item_id,
        "query_param": query_param,
        "name": f"Artikel {item_id}"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_config=None
    )