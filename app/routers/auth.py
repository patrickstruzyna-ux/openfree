# app/routers/auth.py
"""
FastAPI-Router für Authentifizierungsendpunkte

Dieses Modul implementiert Authentifizierungsfunktionen wie:
- Benutzeranmeldung (Login)
- Token-Aktualisierung (Refresh)
- Benutzerregistrierung

Die Endpunkte verwenden OAuth2 mit Password Flow und JWT-Tokens.
"""

from datetime import datetime, timedelta
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

# Annahme: Existierende Projektstruktur
from app.db.base import get_db
from app.db.models import User  # Annahme: User-Modell existiert in models.py
from app.schemas.auth import Token, TokenData, UserCreate, UserResponse

# Router-Instanz erstellen
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
    responses={
        401: {"description": "Unauthorized"},
        400: {"description": "Bad Request"},
    },
)

# Konfiguration für JWT-Tokens
SECRET_KEY = "a_very_secret_key_that_should_be_changed_in_production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Passwort-Hashing Kontext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 Schema für Token-Authentifizierung
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Überprüft ein Klartextpasswort gegen einen gehashten Wert."""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Erzeugt einen bcrypt-Hash für ein Passwort."""
    return pwd_context.hash(password)

def authenticate_user(
    db: Session, 
    username: str, 
    password: str
) -> Optional[User]:
    """Authentifiziert einen Benutzer anhand von Benutzername und Passwort."""
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

def create_access_token(
    data: dict, 
    expires_delta: timedelta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
) -> str:
    """Erstellt ein JWT Access-Token mit Ablaufzeit."""
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Session = Depends(get_db)
) -> User:
    """Holt den aktuellen Benutzer aus dem JWT-Token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user

@router.post("/login", response_model=Token)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db)
):
    """Endpunkt zur Benutzeranmeldung und Token-Erstellung."""