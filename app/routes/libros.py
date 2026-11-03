import base64

import cloudinary
import cloudinary.uploader
from fastapi import APIRouter, Depends, File, HTTPException, Query, Response, UploadFile, status
from sqlalchemy.orm import Session
from sqlalchemy import func, select
from typing import List, Optional

from app.core.config import get_settings
from app.core.dependencies import get_db, paginacion
from app.core.exceptions import NoEncontrado
from app.schemas.libro import LibroCreate, LibroUpdate, LibroResponse
from app.controllers import libro as libro_controller
from app.controllers.libro import OrdenLibro
from app.core.dependencies import Admin, Staff
from app.models.autor import Autor
from app.models.categoria import Categoria
from app.models.libro import Libro
from app.schemas.pagina import Pagina

router = APIRouter(prefix="/libros", tags=["Libros"])

PORTADA_MAX_BYTES = 5 * 1024 * 1024
PORTADA_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}


@router.put("/{id}/portada", response_model=LibroResponse)
async def subir_portada(
    id: int,
    staff: Staff,
    archivo: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    libro = db.get(Libro, id)
    if libro is None:
        raise NoEncontrado("Libro no encontrado")
    if archivo.content_type not in PORTADA_CONTENT_TYPES:
        raise HTTPException(status_code=415, detail="La portada debe ser JPG, PNG o WebP")

    contenido = await archivo.read(PORTADA_MAX_BYTES + 1)
    if len(contenido) > PORTADA_MAX_BYTES:
        raise HTTPException(status_code=413, detail="La portada no puede superar 5 MB")
    if not contenido:
        raise HTTPException(status_code=400, detail="El archivo esta vacio")

    cloudinary_url = get_settings().cloudinary_url
    if cloudinary_url is None:
        raise HTTPException(status_code=503, detail="Cloudinary no esta configurado")

    cloudinary.config(url=cloudinary_url.get_secret_value(), secure=True)
    data_uri = f"data:{archivo.content_type};base64,{base64.b64encode(contenido).decode('ascii')}"
    try:
        resultado = cloudinary.uploader.upload(
            data_uri,
            folder="biblioteca/portadas",
            public_id=f"libro_{id}",
            overwrite=True,
            invalidate=True,
            resource_type="image",
            allowed_formats=["jpg", "jpeg", "png", "webp"],
        )
    except cloudinary.exceptions.Error as exc:
        raise HTTPException(status_code=502, detail="No se pudo subir la portada a Cloudinary") from exc

    libro.portada_url = resultado["secure_url"]
    libro.portada_public_id = resultado["public_id"]
    db.commit()
    return libro_controller.get_libro_by_id(db, id)

@router.get("/", response_model=Pagina[LibroResponse])
def listar_libros(
    buscar: Optional[str] = None,
    autor: Optional[str] = None,
    categoria_id: Optional[int] = None,
    desde: Optional[int] = None,
    hasta: Optional[int] = None,
    orden: Optional[OrdenLibro] = None,
    db: Session = Depends(get_db),
    pag: dict = Depends(paginacion)
):
    items = libro_controller.get_libros(
        db, pag["skip"], pag["limit"], buscar, autor, categoria_id, desde, hasta, orden
    )
    q = select(func.count()).select_from(Libro)
    if buscar: q = q.where(Libro.titulo.ilike(f"%{buscar}%"))
    if autor: q = q.where(Libro.autor.has(Autor.nombre.ilike(f"%{autor}%")))
    if categoria_id: q = q.where(Libro.categorias.any(Categoria.id == categoria_id))
    if desde is not None: q = q.where(Libro.anio_publicacion >= desde)
    if hasta is not None: q = q.where(Libro.anio_publicacion <= hasta)
    total = db.scalar(q) or 0
    return {"items": items, "total": total, "skip": pag["skip"], "limit": pag["limit"]}

@router.get("/{id}", response_model=LibroResponse)
def obtener_libro(id: int, db: Session = Depends(get_db)):
    return libro_controller.get_libro_by_id(db, id)

@router.post("/", response_model=LibroResponse, status_code=status.HTTP_201_CREATED)
def crear_libro(libro: LibroCreate, staff: Staff, db: Session = Depends(get_db)):
    return libro_controller.create_libro(db, libro)

@router.patch("/{id}", response_model=LibroResponse)
def actualizar_libro(id: int, libro: LibroUpdate, staff: Staff, db: Session = Depends(get_db)):
    return libro_controller.update_libro(db, id, libro)

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_libro(id: int, admin: Admin, db: Session = Depends(get_db)):
    libro_controller.delete_libro(db, id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get("/autores/{autor_id}/libros", response_model=Pagina[LibroResponse])
def listar_libros_por_autor(
    autor_id: int,
    db: Session = Depends(get_db),
    pag: dict = Depends(paginacion)
):
    items = libro_controller.get_libros_by_autor(db, autor_id, pag["skip"], pag["limit"])
    total = db.scalar(select(func.count()).select_from(Libro).where(Libro.autor_id == autor_id)) or 0
    return {"items": items, "total": total, "skip": pag["skip"], "limit": pag["limit"]}
