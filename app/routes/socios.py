from datetime import date
from typing import Optional

from fastapi import APIRouter, Query, Response, status
from sqlalchemy import func, select

from app.controllers import socio as socio_controller
from app.controllers import prestamo as prestamo_controller
from app.core.dependencies import Admin, CurrentUser, SessionDep, Staff
from app.core.exceptions import Prohibido
from app.models.usuario import RolUsuario
from app.models.prestamo import Prestamo
from app.models.socio import Socio
from app.schemas.pagina import Pagina
from app.schemas.prestamo import PrestamoCreate, PrestamoResponse, PrestamoSocioCreate
from app.schemas.socio import (MultasSocioResponse, SocioActualizarPropio,
                               SocioCreate, SocioResponse, SocioUpdate)

router = APIRouter(prefix="/socios", tags=["Socios"])


def socio_del_usuario(usuario: CurrentUser, db: SessionDep) -> Socio:
    if usuario.socio_id is None:
        raise Prohibido("El usuario no esta vinculado a un socio")
    return socio_controller.get_socio_by_id(db, usuario.socio_id)


@router.get("/me", response_model=SocioResponse)
def mi_perfil(usuario: CurrentUser, db: SessionDep):
    return socio_del_usuario(usuario, db)


@router.patch("/me", response_model=SocioResponse)
def actualizar_mi_perfil(datos: SocioActualizarPropio, usuario: CurrentUser, db: SessionDep):
    socio = socio_del_usuario(usuario, db)
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(socio, campo, " ".join(valor.split()).title() if campo == "nombre" and valor else valor)
    db.commit()
    db.refresh(socio)
    return socio


@router.get("/me/prestamos", response_model=Pagina[PrestamoResponse])
def mis_prestamos(usuario: CurrentUser, db: SessionDep, estado: Optional[str] = None,
                  skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    socio = socio_del_usuario(usuario, db)
    items = prestamo_controller.get_prestamos(db, skip, limit, estado, socio.id)
    query = select(func.count()).select_from(Prestamo).where(Prestamo.socio_id == socio.id)
    if estado == "activo": query = query.where(Prestamo.fecha_devolucion.is_(None), Prestamo.fecha_limite >= date.today())
    elif estado == "vencido": query = query.where(Prestamo.fecha_devolucion.is_(None), Prestamo.fecha_limite < date.today())
    elif estado == "devuelto": query = query.where(Prestamo.fecha_devolucion.is_not(None))
    total = db.scalar(query) or 0
    return {"items": items, "total": total, "skip": skip, "limit": limit}


@router.post("/me/prestamos", response_model=PrestamoResponse, status_code=status.HTTP_201_CREATED)
def crear_mi_prestamo(datos: PrestamoSocioCreate, usuario: CurrentUser, db: SessionDep):
    if usuario.rol != RolUsuario.socio:
        raise Prohibido("Esta operación está disponible solo para socios")
    if usuario.socio_id is None:
        raise Prohibido("El usuario no está vinculado a un socio")
    prestamo = PrestamoCreate(
        libro_id=datos.libro_id,
        socio_id=usuario.socio_id,
        dias=datos.dias,
    )
    return prestamo_controller.create_prestamo(db, prestamo)


@router.get("/me/multas", response_model=MultasSocioResponse)
def mis_multas(usuario: CurrentUser, db: SessionDep):
    socio = socio_del_usuario(usuario, db)
    prestamos = db.scalars(select(Prestamo).where(
        Prestamo.socio_id == socio.id, Prestamo.multa > 0, Prestamo.multa_pagada.is_(False)
    )).all()
    return {"items": [{"prestamo_id": p.id, "multa": p.multa} for p in prestamos],
            "total_adeudado": sum(p.multa for p in prestamos)}


@router.get("", response_model=Pagina[SocioResponse])
def listar_socios(db: SessionDep, staff: Staff, activo: Optional[bool] = None,
                  skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)):
    query = select(Socio)
    if activo is not None: query = query.where(Socio.activo == activo)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = socio_controller.get_socios(db, skip, limit, activo)
    return {"items": items, "total": total, "skip": skip, "limit": limit}


@router.post("", response_model=SocioResponse, status_code=status.HTTP_201_CREATED)
def crear_socio(socio: SocioCreate, db: SessionDep, staff: Staff):
    return socio_controller.create_socio(db, socio)


@router.get("/{id}", response_model=SocioResponse)
def obtener_socio(id: int, db: SessionDep, staff: Staff):
    return socio_controller.get_socio_by_id(db, id)


@router.patch("/{id}", response_model=SocioResponse)
def actualizar_socio(id: int, socio: SocioUpdate, db: SessionDep, staff: Staff):
    return socio_controller.update_socio(db, id, socio)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_socio(id: int, db: SessionDep, admin: Admin):
    socio_controller.delete_socio(db, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
