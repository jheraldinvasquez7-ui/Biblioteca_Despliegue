from typing import Annotated

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.exceptions import NoAutenticado, Prohibido
from app.models.usuario import RolUsuario, Usuario
from app.core.security import leer_access_token

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def paginacion(
    skip: int = Query(0, ge=0, description="Registros a saltar"),
    limit: int = Query(10, ge=1, le=100, description="Límite de registros por página")
):
    return {"skip": skip, "limit": limit}


SessionDep = Annotated[Session, Depends(get_db)]


def get_current_user(db: SessionDep, token: Annotated[str, Depends(leer_access_token)]) -> Usuario:
    try:
        user_id = int(token["sub"])
    except (KeyError, TypeError, ValueError):
        raise NoAutenticado("Token invalido o vencido")
    usuario = db.get(Usuario, user_id)
    if usuario is None:
        raise NoAutenticado("Token invalido o vencido")
    if not usuario.activo:
        raise Prohibido("Usuario inactivo")
    return usuario


CurrentUser = Annotated[Usuario, Depends(get_current_user)]


def requiere_rol(*roles: RolUsuario):
    def verificar(usuario: CurrentUser) -> Usuario:
        if usuario.rol not in roles:
            raise Prohibido()
        return usuario
    return Depends(verificar)


Staff = Annotated[Usuario, requiere_rol(RolUsuario.admin, RolUsuario.bibliotecario)]
Admin = Annotated[Usuario, requiere_rol(RolUsuario.admin)]


