from typing import Optional

from fastapi import APIRouter, Query
from sqlalchemy import func, select

from app.core.dependencies import Admin, SessionDep
from app.models.usuario import RolUsuario, Usuario
from app.schemas.pagina import Pagina
from app.schemas.usuario import UsuarioActivoActualizar, UsuarioCrearStaff, UsuarioRespuesta, UsuarioRolActualizar
from app.controllers import usuario as controller

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.get("", response_model=Pagina[UsuarioRespuesta])
def listar(db: SessionDep, admin: Admin, skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100), rol: Optional[RolUsuario] = None,
           activo: Optional[bool] = None):
    query = select(Usuario)
    if rol is not None: query = query.where(Usuario.rol == rol)
    if activo is not None: query = query.where(Usuario.activo == activo)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = controller.listar_usuarios(db, skip, limit, rol, activo)
    return {"items": items, "total": total, "skip": skip, "limit": limit}


@router.post("", response_model=UsuarioRespuesta, status_code=201)
def crear(datos: UsuarioCrearStaff, db: SessionDep, admin: Admin):
    return controller.crear_usuario(db, datos)


@router.patch("/{usuario_id}/rol", response_model=UsuarioRespuesta)
def cambiar_rol(usuario_id: int, datos: UsuarioRolActualizar, db: SessionDep, admin: Admin):
    return controller.actualizar_rol(db, admin, usuario_id, datos.rol)


@router.patch("/{usuario_id}/activo", response_model=UsuarioRespuesta)
def cambiar_activo(usuario_id: int, datos: UsuarioActivoActualizar, db: SessionDep, admin: Admin):
    return controller.actualizar_activo(db, admin, usuario_id, datos.activo)
