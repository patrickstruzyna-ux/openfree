"""
Service für Passwort-Reset-Operationen

Dieses Modul implementiert die Logik für:
- Generierung von Passwort-Reset-Tokens
- Überprüfung von Passwort-Reset-Tokens
- Aktualisierung von Passwörtern
"""

import secrets
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.db.models import User
from app.services.auth_service import AuthService

class PasswordService:
    def __init__(self):
        self.auth_service = AuthService()
        
    def generate_reset_token(self, user: User) -> str:
        """Generiert ein eindeutiges Reset-Token für den Benutzer"""
        token = secrets.token_urlsafe(32)
        user.reset_token = token
        user.reset_token_expires = datetime.utcnow() + timedelta(hours=1)
        return token
        
    def verify_reset_token(self, db: Session, token: str) -> Optional[User]:
        """Überprüft das Reset-Token und gibt den zugehörigen Benutzer zurück"""
        if not token:
            return None
            
        user = db.query(User).filter(
            User.reset_token == token,
            User.reset_token_expires > datetime.utcnow()
        ).first()
        
        return user
        
    def reset_password(
        self, 
        db: Session, 
        token: str, 
        new_password: str
    ) -> bool:
        """Setzt das Passwort zurück, wenn das Token gültig ist"""
        user = self.verify_reset_token(db, token)
        if not user:
            return False
            
        # Aktualisiere das Passwort
        user.hashed_password = self.auth_service.hash_password(new_password)
        user.reset_token = None
        user.reset_token_expires = None
        user.updated_at = datetime.utcnow()
        
        db.commit()
        return True
