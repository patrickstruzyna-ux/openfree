# app/api/v1/metrics.py
"""
Prometheus Metriken-Endpunkt für Anwendungsmonitoring

Dieses Modul implementiert einen /metrics-Endpunkt zur Bereitstellung von Systemmetriken
im Prometheus-Format. Der Endpunkt ermöglicht die Überwachung der Anwendungsleistung
und Ressourcennutzung durch Prometheus.
"""

from fastapi import APIRouter, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

# Erstelle einen API-Router für Monitoring-Endpunkte
router = APIRouter(
    tags=["metrics"],
    responses={404: {"description": "Not found"}},
)

@router.get("/metrics")
async def metrics() -> Response:
    """
    Liefert Metriken im Prometheus-Format für das Monitoring.
    
    Dieser Endpunkt stellt System- und Anwendungsmetriken bereit, die von
    Prometheus abgerufen werden können. Die Daten umfassen standardmäßig:
    - Python- und Prozess-spezifische Metriken
    - HTTP-Anfragestatistiken (sobald Middleware integriert ist)
    - Benutzerdefinierte Anwendungsmetriken
    
    Returns:
        Response: Metrikdaten im Textformat mit passendem Content-Type
    """
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )