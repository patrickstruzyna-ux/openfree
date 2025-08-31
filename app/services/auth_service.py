# app/services/auth_service.py
"""
Authentifizierungsservice für Passwort-Hashing und JWT-Operationen

Dieses Modul stellt Dienstfunktionen zur Verfügung für:
- Passwort-Hashing und -Verifikation mit bcrypt
- Erstellung und Validierung von JWT-Tokens
"""

import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from app.core.config import settings
from app.core.exceptions import AuthException

class AuthService:
    """Kapselt Authentifizierungslogik für die Anwendung"""
    
    @staticmethod
    def create_password_hash(password: str) -> str:
        """
        Erzeugt einen sicheren bcrypt-Hash für ein Passwort
        
        Args:
            password: Klartext-Passwort
            
        Returns:
            Gehashtes Passwort als String
        """
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """
        Überprüft ein Klartext-Passwort gegen einen bcrypt-Hash
        
        Args:
            plain_password: Zu überprüfendes Passwort
            hashed_password: Gespeicherter Passwort-Hash
            
        Returns:
            Boolescher Wert, ob die Passwörter übereinstimmen
        """
        plain_bytes = plain_password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(plain_bytes, hashed_bytes)

    @staticmethod
    def create_access_token(
        data: Dict[str, Any], 
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Erstellt ein JWT-Zugriffstoken mit Nutzdaten
        
        Args:
            data: Enthält die Nutzdaten für das Token
            expires_delta: Optionale Token-Gültigkeitsdauer
            
        Returns:
            Kodiertes JWT als String
        """
        to_encode = data.copy()
        expire = datetime.utcnow() + (
            expires_delta or timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
        )
        to_encode.update({"exp": expire})
        return jwt.encode(
            to_encode,
            settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ALGORITHM
        )

    @staticmethod
    def authenticate_user(
        db: Session, 
        username: str, 
        password: str
    ) -> Optional[User]:
        """
        Authentifiziert einen Benutzer anhand von Benutzername und Passwort
        
        Args:
            db: Datenbank-Session
            username: Benutzername
            password: Passwort
            
        Returns:
            User-Objekt bei Erfolg, sonst None
        """
        user = db.query(User).filter(User.username == username).first()
        if not user:
            return None
        if not AuthService.verify_password(password, user.hashed_password):
            return None
        return user

    @staticmethod
    def refresh_access_token(refresh_token: str) -> str:
        """
        Erstellt ein neues Zugriffstoken basierend auf einem Refresh-Token
        
        Args:
            refresh_token: Gültiges Refresh-Token
            
        Returns:
            Neues JWT-Zugriffstoken
            
        Raises:
            AuthException: Bei ungültigem oder abgelaufenem Token
        """
        try:
            payload = jwt.decode(
                refresh_token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            # Erstelle neues Zugriffstoken mit gleichen Nutzdaten
            return AuthService.create_access_token(
                data={"sub": payload.get("sub")}
            )
        except jwt.PyJWTError as e:
            raise AuthException(f"Ungültiges Refresh-Token: {str(e)}")

    @staticmethod
    def decode_access_token(token: str) -> Dict[str, Any]:
        """
        Dekodiert und validiert ein JWT-Zugriffstoken
        
        Args:
            token: JWT-Zugriffstoken
            
        Returns:
            Dekodierte Token-Nutzdaten
            
        Raises:
            AuthException: Bei abgelaufenem oder ungültigem Token
        """
        try:
            payload = jwt.decode(
                token,
                settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ALGORITHM]
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise AuthException("Token abgelaufen")
        except jwt.PyJWTError as e:
            raise AuthException(f"Ungültiges Token: {str(e)}")

# Globale Service-Instanz für einfachen Zugriff
auth_service = AuthService()
