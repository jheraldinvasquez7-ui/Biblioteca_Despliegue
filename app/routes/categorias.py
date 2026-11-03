from fastapi import APIRouter, Depends, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.controllers import categoria as categoria_controller
from app.core.dependencies import Admin, Staff, get_db, paginacion
from app.models.categoria import Categoria
from app.schemas.categoria import CategoriaCreate, CategoriaResponse, CategoriaUpdate
from app.schemas.pagina import Pagina

router = APIRouter(prefix="/categorias", tags=["Categorias"])


@router.get("", response_model=Pagina[CategoriaResponse])
def listar_categorias(db: Session = Depends(get_db), pag: dict = Depends(paginacion)):
    items = categoria_controller.get_categorias(db, pag["skip"], pag["limit"])
    total = db.scalar(select(func.count()).select_from(Categoria)) or 0
    return {"items": items, "total": total, "skip": pag["skip"], "limit": pag["limit"]}


@router.post("", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def crear_categoria(categoria: CategoriaCreate, staff: Staff, db: Session = Depends(get_db)):
    return categoria_controller.create_categoria(db, categoria)


@router.patch("/{id}", response_model=CategoriaResponse)
def actualizar_categoria(id: int, categoria: CategoriaUpdate, staff: Staff, db: Session = Depends(get_db)):
    return categoria_controller.update_categoria(db, id, categoria)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_categoria(id: int, admin: Admin, db: Session = Depends(get_db)):
    categoria_controller.delete_categoria(db, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
