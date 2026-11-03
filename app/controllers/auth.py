from datetime import date, datetime, timedelta, timezone

import jwt
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import CuentaBloqueada, Conflicto, NoAutenticado, Prohibido, ReglaNegocio
from app.core.security import crear_token, hashear_password, verificar_password
from app.models.refresh_token import RefreshToken
from app.models.socio import Socio
from app.models.usuario import RolUsuario, Usuario
from app.schemas.auth import CambiarPassword
from app.schemas.usuario import UsuarioRegistro

settings = get_settings()


def registrar_socio(db: Session, datos: UsuarioRegistro) -> Usuario:
    email = str(datos.email).strip().lower()
    existe = db.scalar(select(Usuario.id).where(func.lower(Usuario.email) == email))
    existe_socio = db.scalar(select(Socio.id).where(func.lower(Socio.email) == email))
    if existe or existe_socio:
        raise Conflicto("El email ya esta registrado")
    socio = Socio(nombre=" ".join(datos.nombre.split()).title(), email=email,
                  telefono=datos.telefono, activo=True, fecha_alta=date.today())
    usuario = Usuario(email=email, nombre=socio.nombre,
                      password_hash=hashear_password(datos.password),
                      rol=RolUsuario.socio, activo=True, socio=socio)
    try:
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
    except Exception:
        db.rollback()
        raise
    return usuario


def _crear_par_tokens(db: Session, usuario: Usuario) -> dict:
    access_seconds = settings.access_token_expire_minutes * 60
    refresh_duration = timedelta(days=settings.refresh_token_expire_days)
    access, _ = crear_token(usuario, "access", timedelta(seconds=access_seconds))
    refresh, jti = crear_token(usuario, "refresh", refresh_duration)
    db.add(RefreshToken(jti=jti, usuario_id=usuario.id,
                        expira_en=datetime.now(timezone.utc) + refresh_duration))
    db.commit()
    return {"access_token": access, "refresh_token": refresh,
            "token_type": "bearer", "expires_in": access_seconds}


def login(db: Session, email: str, password: str) -> dict:
    email = email.strip().lower()
    usuario = db.scalar(select(Usuario).where(func.lower(Usuario.email) == email))
    if usuario is None or not verificar_password(password, usuario.password_hash):
        if usuario is not None:
            ahora = datetime.now(timezone.utc)
            bloqueado_hasta = usuario.bloqueado_hasta
            if bloqueado_hasta and bloqueado_hasta.tzinfo is None:
                bloqueado_hasta = bloqueado_hasta.replace(tzinfo=timezone.utc)
            elif bloqueado_hasta:
                bloqueado_hasta = bloqueado_hasta.astimezone(timezone.utc)
            if bloqueado_hasta and bloqueado_hasta > ahora:
                raise CuentaBloqueada()
            usuario.intentos_fallidos += 1
            if usuario.intentos_fallidos >= 5:
                usuario.bloqueado_hasta = ahora + timedelta(minutes=15)
                db.commit()
                raise CuentaBloqueada()
            db.commit()
        raise NoAutenticado("Credenciales inv\u00e1lidas")
    bloqueado_hasta = usuario.bloqueado_hasta
    if bloqueado_hasta and bloqueado_hasta.tzinfo is None:
        bloqueado_hasta = bloqueado_hasta.replace(tzinfo=timezone.utc)
    elif bloqueado_hasta:
        bloqueado_hasta = bloqueado_hasta.astimezone(timezone.utc)
    if bloqueado_hasta and bloqueado_hasta > datetime.now(timezone.utc):
        raise CuentaBloqueada()
    if not usuario.activo:
        raise Prohibido("Usuario inactivo")
    usuario.intentos_fallidos = 0
    usuario.bloqueado_hasta = None
    db.commit()
    return _crear_par_tokens(db, usuario)


def rotar_refresh(db: Session, token: str) -> dict:
    payload = _decodificar_refresh(token)
    jti = payload.get("jti")
    try:
        usuario_id = int(payload.get("sub", ""))
    except ValueError:
        raise NoAutenticado("Token invalido")
    stored = db.scalar(select(RefreshToken).where(RefreshToken.jti == jti))
    usuario = db.get(Usuario, usuario_id)
    if stored is None or usuario is None:
        raise NoAutenticado("Refresh token invalido")
    if stored.revocado:
        db.execute(update(RefreshToken).where(RefreshToken.usuario_id == usuario_id).values(revocado=True))
        db.commit()
        raise NoAutenticado("Refresh token reutilizado; sesiones revocadas")
    expiry = stored.expira_en
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    if expiry <= datetime.now(timezone.utc) or not usuario.activo:
        raise NoAutenticado("Refresh token invalido o vencido")
    stored.revocado = True
    db.commit()
    return _crear_par_tokens(db, usuario)


def _decodificar_refresh(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.secret_key.get_secret_value(), algorithms=[settings.algorithm])
    except jwt.InvalidTokenError:
        raise NoAutenticado("Refresh token invalido o vencido")
    if payload.get("type") != "refresh":
        raise NoAutenticado("Tipo de token invalido")
    return payload


def cerrar_sesion(db: Session, token: str, usuario_id: int) -> None:
    payload = _decodificar_refresh(token)
    stored = db.scalar(select(RefreshToken).where(RefreshToken.jti == payload.get("jti")))
    if stored is None or stored.revocado or stored.usuario_id != usuario_id:
        raise NoAutenticado("Refresh token invalido")
    stored.revocado = True
    db.commit()


def cambiar_password(db: Session, usuario: Usuario, datos: CambiarPassword) -> None:
    if not verificar_password(datos.password_actual, usuario.password_hash):
        raise ReglaNegocio("La contrasena actual es incorrecta")
    if len(datos.password_nueva) < 8 or not any(c.isupper() for c in datos.password_nueva) or not any(c.islower() for c in datos.password_nueva) or not any(c.isdigit() for c in datos.password_nueva):
        raise ReglaNegocio("La nueva contrasena debe incluir mayuscula, minuscula y numero")
    usuario.password_hash = hashear_password(datos.password_nueva)
    db.execute(update(RefreshToken).where(RefreshToken.usuario_id == usuario.id).values(revocado=True))
    db.commit()
