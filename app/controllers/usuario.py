from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.exceptions import Conflicto, NoEncontrado, ReglaNegocio
from app.core.security import hashear_password
from app.models.refresh_token import RefreshToken
from app.models.usuario import RolUsuario, Usuario
from app.schemas.usuario import UsuarioCrearStaff


def listar_usuarios(db: Session, skip: int, limit: int, rol: RolUsuario | None, activo: bool | None):
    query = select(Usuario)
    if rol is not None:
        query = query.where(Usuario.rol == rol)
    if activo is not None:
        query = query.where(Usuario.activo == activo)
    return db.scalars(query.order_by(Usuario.id).offset(skip).limit(limit)).all()


def crear_usuario(db: Session, datos: UsuarioCrearStaff) -> Usuario:
    email = str(datos.email).strip().lower()
    if db.scalar(select(Usuario.id).where(func.lower(Usuario.email) == email)):
        raise Conflicto("El email ya esta registrado")
    if datos.rol == RolUsuario.socio:
        raise ReglaNegocio("Este endpoint solo crea bibliotecarios o administradores")
    usuario = Usuario(email=email, nombre=" ".join(datos.nombre.split()).title(),
                      password_hash=hashear_password(datos.password), rol=datos.rol)
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


def actualizar_rol(db: Session, actor: Usuario, usuario_id: int, rol: RolUsuario) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise NoEncontrado("Usuario no encontrado")
    if usuario.id == actor.id and usuario.rol == RolUsuario.admin and rol != RolUsuario.admin:
        raise ReglaNegocio("Un administrador no puede quitarse su propio rol")
    if usuario.rol == RolUsuario.admin and rol != RolUsuario.admin:
        activos = db.scalar(select(func.count()).select_from(Usuario).where(Usuario.rol == RolUsuario.admin, Usuario.activo.is_(True))) or 0
        if activos <= 1:
            raise ReglaNegocio("Debe existir al menos un administrador activo")
    usuario.rol = rol
    db.execute(update(RefreshToken).where(RefreshToken.usuario_id == usuario.id).values(revocado=True))
    db.commit()
    db.refresh(usuario)
    return usuario


def actualizar_activo(db: Session, actor: Usuario, usuario_id: int, activo: bool) -> Usuario:
    usuario = db.get(Usuario, usuario_id)
    if usuario is None:
        raise NoEncontrado("Usuario no encontrado")
    if usuario.id == actor.id and not activo:
        raise ReglaNegocio("Un administrador no puede desactivarse a si mismo")
    if usuario.rol == RolUsuario.admin and not activo:
        activos = db.scalar(select(func.count()).select_from(Usuario).where(Usuario.rol == RolUsuario.admin, Usuario.activo.is_(True))) or 0
        if activos <= 1:
            raise ReglaNegocio("Debe existir al menos un administrador activo")
    usuario.activo = activo
    if not activo:
        db.execute(update(RefreshToken).where(RefreshToken.usuario_id == usuario.id).values(revocado=True))
    db.commit()
    db.refresh(usuario)
    return usuario
