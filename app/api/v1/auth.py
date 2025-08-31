# app/api/v1/auth.py
"""
Authentifizierungsendpunkte für die Anwendung

Dieses Modul implementiert API-Endpunkte für:
- Benutzeranmeldung (Login)
- Token-Aktualisierung (Refresh)

Die Endpunkte nutzen JWT (JSON Web Tokens) für die Authentifizierung
und bcrypt für die Passwortverifikation.
"""

from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from jose import jwt
from passlib.context import CryptContext
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from app.db.session import get_db
from app.models.user import User
from app.services.auth_service import AuthService

router = APIRouter()

# Rate Limiter konfigurieren
limiter = Limiter(key_func=get_remote_address, default_limits=["5 per minute"])

# Konfiguration
SECRET_KEY = "your-secret-key"  # In Produktion aus Umgebungsvariablen laden
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

@router.post("/login", response_model=Token)
@limiter.limit("5 per minute")
async def login_for_access_token(
    request: Request,  # Hinzugefügt für Limiter
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    user = AuthService.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Falscher Benutzername oder Passwort",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = AuthService.create_access_token(
        data={"sub": user.username}, 
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/logout")
async def logout():
    # In einer echten Implementierung würde der Token invalidiert werden
    return {"message": "Erfolgreich abgemeldet"}

@router.post("/refresh", response_model=Token)
@limiter.limit("5 per minute")
async def refresh_access_token(
    request: Request,  # Hinzugefügt für Limiter
    refresh_token: str
):
    # Hier würde die Refresh-Logik implementiert werden
    new_access_token = AuthService.refresh_access_token(refresh_token)
    return {"access_token": new_access_token, "token_type": "bearer"}

from pydantic import BaseModel, EmailStr
from app.services.password_service import PasswordService

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str

password_service = PasswordService()

@router.post("/request-reset", status_code=status.HTTP_200_OK)
async def request_password_reset(
    reset_request: PasswordResetRequest,
    db: Session = Depends(get_db)
):
    """Sendet einen Passwort-Reset-Link an die E-Mail-Adresse"""
    user = db.query(User).filter(User.email == reset_request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kein Benutzer mit dieser E-Mail gefunden"
        )
    
    token = password_service.generate_reset_token(user)
    db.commit()
    
    # In der Praxis: Hier würde eine E-Mail mit dem Token gesendet werden
    # Wir geben das Token für Testzwecke zurück
    return {"message": "Reset-Token generiert", "token": token}

@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(
    reset_data: PasswordResetConfirm,
    db: Session = Depends(get_db)
):
    """Setzt das Passwort mit einem gültigen Reset-Token zurück"""
    success = password_service.reset_password(db, reset_data.token, reset_data.new_password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ungültiges oder abgelaufenes Token"
        )
    
    return {"message": "Passwort erfolgreich zurückgesetzt"}
