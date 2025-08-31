# app/db/models.py
"""
Datenbankmodelle für die Anwendung

Dieses Modul definiert alle ORM-Modelle für die Datenbank der Anwendung.
Aktuell enthält es das User-Modell für Authentifizierungszwecke.
"""

from sqlalchemy import Boolean, Column, Integer, String, DateTime
from sqlalchemy.orm import relationship

from app.db.base import Base

from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    MANAGER = "manager"

class User(Base):
    """
    Benutzermodell für Authentifizierung und Autorisierung
    
    Attribute:
        id (int): Primärschlüssel des Benutzers
        email (str): Eindeutige E-Mail-Adresse des Benutzers
        hashed_password (str): Gehashtes Passwort für Sicherheit
        is_active (bool): Status ob der Benutzer aktiv ist
        is_superuser (bool): Status ob der Benutzer Adminrechte hat
        role (UserRole): Rolle des Benutzers für RBAC
        reset_token (str): Token für Passwort-Reset (optional)
        reset_token_expires (datetime): Ablaufdatum des Reset-Tokens (optional)
    """
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean(), default=True)
    is_superuser = Column(Boolean(), default=False)
    role = Column(String, default=UserRole.USER.value)
    reset_token = Column(String, nullable=True)
    reset_token_expires = Column(DateTime, nullable=True)
    
    # Definiert eine Beziehung zu anderen Modellen (z.B. für erweiterte Profile)
    # profile = relationship("Profile", back_populates="user", uselist=False)
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"
