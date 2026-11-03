from typing import Optional

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.controllers import autor as autor_controller
from app.controllers import libro as libro_controller
from app.core.dependencies import Admin, Staff, get_db, paginacion
from app.models.autor import Autor
from app.models.libro import Libro
from app.schemas.autor import AutorCreate, AutorResponse, AutorUpdate
from app.schemas.libro import LibroResponse
from app.schemas.pagina import Pagina

router = APIRouter(prefix="/autores", tags=["Autores"])


@router.get("", response_model=Pagina[AutorResponse])
def listar_autores(nacionalidad: Optional[str] = None, db: Session = Depends(get_db), pag: dict = Depends(paginacion)):
    items = autor_controller.get_autores(db, pag["skip"], pag["limit"], nacionalidad)
    query = select(func.count()).select_from(Autor)
    if nacionalidad: query = query.where(Autor.nacionalidad.ilike(f"%{nacionalidad}%"))
    total = db.scalar(query) or 0
    return {"items": items, "total": total, "skip": pag["skip"], "limit": pag["limit"]}


@router.get("/{id}", response_model=AutorResponse)
def obtener_autor(id: int, db: Session = Depends(get_db)):
    return autor_controller.get_autor_by_id(db, id)


@router.post("", response_model=AutorResponse, status_code=status.HTTP_201_CREATED)
def crear_autor(autor: AutorCreate, staff: Staff, db: Session = Depends(get_db)):
    return autor_controller.create_autor(db, autor)


@router.patch("/{id}", response_model=AutorResponse)
def actualizar_autor(id: int, autor: AutorUpdate, staff: Staff, db: Session = Depends(get_db)):
    return autor_controller.update_autor(db, id, autor)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_autor(id: int, admin: Admin, db: Session = Depends(get_db)):
    autor_controller.delete_autor(db, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{id}/libros", response_model=Pagina[LibroResponse])
def listar_libros_de_autor(id: int, db: Session = Depends(get_db), pag: dict = Depends(paginacion)):
    items = libro_controller.get_libros_by_autor(db, id, pag["skip"], pag["limit"])
    total = db.scalar(select(func.count()).select_from(Libro).where(Libro.autor_id == id)) or 0
    return {"items": items, "total": total, "skip": pag["skip"], "limit": pag["limit"]}
