"""
Abhängigkeiten für Autorisierung und Berechtigungen

Dieses Modul definiert Abhängigkeiten für die rollenbasierte Zugriffskontrolle (RBAC)
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.db.models import User, UserRole
from app.services.auth_service import AuthService

def get_current_user(
    token: str = Depends(AuthService.oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Holt den aktuellen authentifizierten Benutzer"""
    auth_service = AuthService()
    user = auth_service.get_current_user(token, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ungültige Authentifizierungsdaten",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

def require_role(role: UserRole):
    """Abhängigkeit zur Überprüfung von Benutzerrollen"""
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role != role and not current_user.is_superuser:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unzureichende Berechtigungen"
            )
        return current_user
    return role_checker

def require_self_or_admin(user_id: int, current_user: User = Depends(get_current_user)):
    """Prüft ob Benutzer sich selbst oder Admin ist"""
    if current_user.id != user_id and current_user.role != UserRole.ADMIN and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Unzureichende Berechtigungen"
        )
    return current_user

# Spezifische Rollenabhängigkeiten
require_admin = require_role(UserRole.ADMIN)
require_manager = require_role(UserRole.MANAGER)
