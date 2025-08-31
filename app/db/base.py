# app/db/base.py
"""
Deklarative Basisklasse für SQLAlchemy Modelle

Dieses Modul definiert die Basisklasse für alle Datenbankmodelle der Anwendung.
Es stellt eine konsistente Grundlage für die ORM-Modellierung mit SQLAlchemy bereit.
"""

from sqlalchemy.orm import declarative_base

# Erstellt eine deklarative Basisklasse für SQLAlchemy Modelle
# Diese Basisklasse wird von allen Datenbankmodellen geerbt
Base = declarative_base()