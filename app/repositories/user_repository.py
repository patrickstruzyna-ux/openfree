# app/repositories/user_repository.py
"""
Benutzer-Repository für CRUD-Operationen und Authentifizierungslogik

Dieses Modul stellt eine Repository-Klasse für alle Datenbankoperationen 
im Zusammenhang mit Benutzern bereit, einschließlich:
- Benutzerregistrierung und -verwaltung
- Authentifizierungslogik
- Passwort-Hashing und -Verifikation
"""

from sqlalchemy.orm import Session
from passlib.context import CryptContext
from typing import Optional
from app.models.user import User  # Annahme: User-Modell existiert in app.models.user

# Passwort-Hashing-Kontext mit bcrypt als primärem Schema
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserRepository:
    """Repository für Benutzerdatenbankoperationen"""

    def __init__(self, db_session: Session):
        """
        Initialisiert das Repository mit einer Datenbanksitzung
        
        Args:
            db_session: SQLAlchemy Datenbanksitzung
        """
        self.db_session = db_session

    def create(self, user_data: dict) -> User:
        """
        Erstellt einen neuen Benutzer in der Datenbank
        
        Args:
            user_data: Dictionary mit Benutzerdaten
                      Muss 'email' und 'password' enthalten
        
        Returns:
            Das erstellte User-Objekt
        
        Raises:
            ValueError: Wenn erforderliche Felder fehlen
        """
        if "email" not in user_data or "password" not in user_data:
            raise ValueError("Email and password are required")

        # Passwort hashen
        hashed_password = self._hash_password(user_data["password"])
        
        # User-Objekt erstellen
        user = User(
            email=user_data["email"],
            hashed_password=hashed_password,
            **{k: v for k, v in user_data.items() if k not in ["password"]}
        )
        
        # Zur Datenbank hinzufügen und committen
        self.db_session.add(user)
        self.db_session.commit()
        self.db_session.refresh(user)
        return user

    def get_by_id(self, user_id: int) -> Optional[User]:
        """
        Holt einen Benutzer anhand der ID
        
        Args:
            user_id: ID des gesuchten Benutzers
        
        Returns:
            User-Objekt oder None wenn nicht gefunden
        """
        return self.db_session.query(User).filter(User.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[User]:
        """
        Holt einen Benutzer anhand der E-Mail-Adresse
        
        Args:
            email: E-Mail-Adresse des gesuchten Benutzers
        
        Returns:
            User-Objekt oder None wenn nicht gefunden
        """
        return self.db_session.query(User).filter(User.email == email).first()

    def update(self, user_id: int, update_data: dict) -> Optional[User]:
        """
        Aktualisiert Benutzerdaten
        
        Args:
            user_id: ID des zu aktualisierenden Benutzers
            update_data: Dictionary mit zu aktualisierenden Feldern
        
        Returns:
            Aktualisiertes User-Objekt oder None bei nicht existierender ID
        """
        user = self.get_by_id(user_id)
        if not user:
            return None

        # Passwort separat behandeln
        if "password" in update_data:
            update_data["hashed_password"] = self._hash_password(update_data.pop("password"))
        
        # Felder aktualisieren
        for key, value in update_data.items():
            setattr(user, key, value)
        
        self.db_session.commit()
        self.db_session.refresh(user)
        return user

    def delete(self, user_id: int) -> bool:
        """
        Löscht einen Benutzer
        
        Args:
            user_id: ID des zu löschenden Benutzers
        
        Returns:
            True bei Erfolg, False wenn Benutzer nicht existiert
        """
        user = self.get_by_id(user_id)
        if not user:
            return False
        
        self.db_session.delete(user)
        self.db_session.commit()
        return True

    def authenticate(self, email: str, password: str) -> Optional[User]:
        """
        Authentifiziert einen Benutzer anhand von E-Mail und Passwort
        
        Args:
            email: Benutzer-E-Mail
            password: Klartext-Passwort
        
        Returns:
            User-Objekt bei Erfolg, sonst None
        """
        user = self.get_by_email(email)
        if not user:
            return None
        if not self._verify_password(password, user.hashed_password):
            return None
        return user

    def _hash_password(self, password: str) -> str:
        """
        Generiert einen Passwort-Hash
        
        Args:
            password: Klartext-Passwort
        
        Returns:
            Gehashtes Passwort
        """
        return pwd_context.hash(password)

    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Überprüft ein Klartext-Passwort gegen einen Hash
        
        Args:
            plain_password: Zu überprüfendes Passwort
            hashed_password: Gespeicherter Passwort-Hash
        
        Returns:
            True wenn Passwort korrekt, sonst False
        """
        return pwd_context.verify(plain_password, hashed_password)