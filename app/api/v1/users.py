# app/api/v1/users.py
"""
Benutzerverwaltungs-Endpunkte für CRUD-Operationen

Dieses Modul implementiert die API-Endpunkte für:
- Erstellen von Benutzern
- Lesen von Benutzerdaten
- Aktualisieren von Benutzern
- Löschen von Benutzern
"""

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.db.models.user import User
from app.services.auth_service import AuthService
from app.dependencies import get_current_user, require_self_or_admin, require_admin

router = APIRouter()

auth_service = AuthService()

# Pydantic Modelle für Request/Response-Validierung
from app.db.models import UserRole

class UserCreate(BaseModel):
    """Schema für Benutzererstellung"""
    username: str
    email: str
    password: str
    role: Optional[UserRole] = UserRole.USER

class UserUpdate(BaseModel):
    """Schema für Benutzeraktualisierung"""
    username: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None

class UserResponse(BaseModel):
    """Response-Schema für Benutzerdaten"""
    id: int
    username: str
    email: str
    role: UserRole
    created_at: datetime
    updated_at: datetime
    is_active: bool

    class Config:
        orm_mode = True

@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Benutzer aktualisieren",
    tags=["Benutzerverwaltung"]
)
def update_user(
    user_id: int, 
    user_update: UserUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_self_or_admin)
):
    # Die require_self_or_admin Dependency prüft, ob der Benutzer sich selbst oder Admin ist
    """
    Aktualisiert einen bestehenden Benutzer
    
    - **username**: Neuer Benutzername (optional)
    - **email**: Neue E-Mail-Adresse (optional)
    - **password**: Neues Passwort (optional)
    - **role**: Neue Rolle (optional)
    - **is_active**: Aktivierungsstatus (optional)
    """
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Benutzer nicht gefunden"
        )
    
    # Aktualisiere Felder, wenn angegeben
    if user_update.username:
        # Prüfe auf existierenden Benutzernamen
        existing_user = db.query(User).filter(
            User.username == user_update.username,
            User.id != user_id
        ).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Benutzername bereits vergeben"
            )
        db_user.username = user_update.username
    
    if user_update.email:
        # Prüfe auf existierende E-Mail
        existing_email = db.query(User).filter(
            User.email == user_update.email,
            User.id != user_id
        ).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="E-Mail bereits vergeben"
            )
        db_user.email = user_update.email
    
    if user_update.password:
        db_user.hashed_password = auth_service.hash_password(user_update.password)
    
    if user_update.role:
        db_user.role = user_update.role
    
    if user_update.is_active is not None:
        db_user.is_active = user_update.is_active
    
    db_user.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_user)
    return db_user

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Benutzer deaktivieren",
    tags=["Benutzerverwaltung"]
)
def deactivate_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_self_or_admin)
):
    # Die require_self_or_admin Dependency prüft, ob der Benutzer sich selbst oder Admin ist
    """
    Deaktiviert einen Benutzer (soft delete)
    
    Setzt das Feld is_active auf False, anstatt den Datensatz zu löschen
    """
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Benutzer nicht gefunden"
        )
    
    db_user.is_active = False
    db_user.updated_at = datetime.utcnow()
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.patch(
    "/{user_id}/activate",
    response_model=UserResponse,
    summary="Benutzer aktivieren",
    tags=["Benutzerverwaltung"]
)
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    # Nur Administratoren dürfen Benutzer aktivieren
    """
    Aktiviert einen deaktivierten Benutzer
    """
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Benutzer nicht gefunden"
        )
    
    db_user.is_active = True
    db_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_user)
    return db_user
@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Neuen Benutzer erstellen",
    tags=["Benutzerverwaltung"],
    dependencies=[Depends(require_admin)]
)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # Nur Administratoren dürfen neue Benutzer erstellen
    # Die Autorisierung wird durch die require_admin Dependency sichergestellt
    """
    Erstellt einen neuen Benutzer mit den angegebenen Daten
    
    - **username**: Eindeutiger Benutzername
    - **email**: Eindeutige E-Mail-Adresse
    - **password**: Passwort (wird gehasht gespeichert)
    """
    # Prüfe auf existierenden Benutzernamen oder E-Mail
    existing_user = db.query(User).filter(
        (User.username == user.username) | 
        (User.email == user.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Benutzername oder E-Mail bereits vergeben"
        )
    
    # Hashe das Passwort
    hashed_password = auth_service.hash_password(user.password)
    
    # Erstelle neuen Benutzer
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get(
    "/",
    response_model=List[UserResponse],
    summary="Alle aktiven Benutzer abrufen",
    tags=["Benutzerverwaltung"],
    dependencies=[Depends(require_admin)]
)
def read_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """
    Gibt eine Liste aller aktiven Benutzer zurück
    
    - **skip**: Anzahl der zu überspringenden Einträge (Pagination)
    - **limit**: Maximale Anzahl zurückgegebener Einträge
    - Nur Administratoren dürfen alle Benutzer einsehen
    """
    users = db.query(User).filter(
        User.is_active == True
    ).offset(skip).limit(limit).all()
    return users

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Benutzerdetails abrufen",
    tags=["Benutzerverwaltung"]
)
def read_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Gibt Details für einen spezifischen Benutzer zurück
    
    - **user_id**: ID des abzurufenden Benutzers
    - Benutzer können nur ihre eigenen Daten sehen
    - Administratoren können alle Benutzerdaten sehen
    """
    # Autorisierung: Nur der Benutzer selbst oder ein Admin darf die Daten sehen
    if current_user.id != user_id and current_user.role != UserRole.ADMIN and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Unzureichende Berechtigungen"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Benutzer nicht gefunden"
        )
    return user
