# app/api/v1/__init__.py
"""
API Version 1 Package Initialisierung

Dieses Modul initialisiert die Hauptkomponenten für die API Version 1 und dient als zentrale Stelle
zum Zusammenführen aller API-Endpunkte. Es exportiert einen zentralen APIRouter, der alle Routen
der Version 1 enthält.

Struktur:
- Der Hauptrouter (`router`) sammelt alle Endpunkte unter dem /api/v1-Prefix
- Separate Endpoint-Module werden importiert und deren Router eingebunden

Verwendung in der Hauptanwendung:
    from app.api.v1 import router as api_v1_router
    app.include_router(api_v1_router, prefix="/api/v1")
"""

from fastapi import APIRouter

# Erzeuge Haupt-Router für API v1
router = APIRouter()

# Importiere und binde Endpoint-Router hier ein
# Beispiel:
# from .endpoints.users import router as users_router
# from .endpoints.items import router as items_router
# router.include_router(users_router, prefix="/users", tags=["users"])
# router.include_router(items_router, prefix="/items", tags=["items"])

# Aktuell: Noch keine Endpunkte eingebunden - werden später hinzugefügt

# Exportiere den Hauptrouter
__all__ = ["router"]