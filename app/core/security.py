from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

from app.core.config import get_settings
from app.core.exceptions import NoAutenticado
from app.models.usuario import Usuario

settings = get_settings()
password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def hashear_password(password: str) -> str:
    return password_hash.hash(password)


def verificar_password(password: str, hash_guardado: str) -> bool:
    return password_hash.verify(password, hash_guardado)


def crear_token(usuario: Usuario, tipo: str, duracion: timedelta) -> tuple[str, str]:
    ahora = datetime.now(timezone.utc)
    jti = str(uuid4())
    payload = {
        "sub": str(usuario.id), "rol": usuario.rol.value, "type": tipo,
        "iat": ahora, "exp": ahora + duracion, "jti": jti,
    }
    token = jwt.encode(payload, settings.secret_key.get_secret_value(), algorithm=settings.algorithm)
    return token, jti


def leer_access_token(token: str | None = Depends(oauth2_scheme)) -> dict:
    if not token:
        raise NoAutenticado("Token requerido")
    try:
        payload = jwt.decode(
            token,
            settings.secret_key.get_secret_value(),
            algorithms=[settings.algorithm],
        )
    except jwt.InvalidTokenError:
        raise NoAutenticado("Token invalido o vencido")
    if payload.get("type") != "access":
        raise NoAutenticado("Tipo de token invalido")
    return payload
