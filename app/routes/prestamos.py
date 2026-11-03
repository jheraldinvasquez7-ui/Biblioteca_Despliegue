from datetime import date
from typing import Literal, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.controllers import prestamo as prestamo_controller
from app.core.dependencies import CurrentUser, Staff, get_db, paginacion
from app.core.exceptions import NoEncontrado
from app.models.prestamo import Prestamo
from app.models.usuario import RolUsuario
from app.schemas.pagina import Pagina
from app.schemas.prestamo import DevolucionCreate, PrestamoCreate, PrestamoResponse

router = APIRouter(prefix="/prestamos", tags=["Prestamos"])


def _filtrar(query, estado, socio_id, libro_id):
    if socio_id is not None: query = query.where(Prestamo.socio_id == socio_id)
    if libro_id is not None: query = query.where(Prestamo.libro_id == libro_id)
    if estado == "activo": query = query.where(Prestamo.fecha_devolucion.is_(None), Prestamo.fecha_limite >= date.today())
    elif estado == "vencido": query = query.where(Prestamo.fecha_devolucion.is_(None), Prestamo.fecha_limite < date.today())
    elif estado == "devuelto": query = query.where(Prestamo.fecha_devolucion.is_not(None))
    return query


@router.get("", response_model=Pagina[PrestamoResponse])
def listar_prestamos(usuario: CurrentUser, db: Session = Depends(get_db),
                     estado: Optional[Literal["activo", "vencido", "devuelto"]] = None,
                     socio_id: Optional[int] = None, libro_id: Optional[int] = None,
                     pag: dict = Depends(paginacion)):
    if usuario.rol == RolUsuario.socio:
        if usuario.socio_id is None: raise NoEncontrado("Socio no encontrado")
        socio_id = usuario.socio_id
    query = _filtrar(select(Prestamo), estado, socio_id, libro_id)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    items = prestamo_controller.get_prestamos(db, pag["skip"], pag["limit"], estado, socio_id, libro_id)
    return {"items": items, "total": total, "skip": pag["skip"], "limit": pag["limit"]}


@router.get("/{id}", response_model=PrestamoResponse)
def obtener_prestamo(id: int, usuario: CurrentUser, db: Session = Depends(get_db)):
    socio_id = usuario.socio_id if usuario.rol == RolUsuario.socio else None
    return prestamo_controller.get_prestamo_by_id(db, id, socio_id=socio_id)


@router.post("", response_model=PrestamoResponse, status_code=status.HTTP_201_CREATED)
def crear_prestamo(datos: PrestamoCreate, staff: Staff, db: Session = Depends(get_db)):
    return prestamo_controller.create_prestamo(db, datos, registrado_por=staff)


@router.post("/{id}/devolucion", response_model=PrestamoResponse)
def devolver_prestamo(id: int, devolucion: DevolucionCreate, staff: Staff, db: Session = Depends(get_db)):
    return prestamo_controller.registrar_devolucion(db, id, devolucion)


@router.post("/{id}/pago-multa", response_model=PrestamoResponse)
def pagar_multa(id: int, staff: Staff, db: Session = Depends(get_db)):
    return prestamo_controller.pagar_multa(db, id)
