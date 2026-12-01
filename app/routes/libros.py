import base64
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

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
OPEN_LIBRARY_COVERS_HOST = "covers.openlibrary.org"
ARCHIVE_HOST_SUFFIX = ".archive.org"


def _host_is_allowed(host: str | None) -> bool:
    if not host:
        return False
    normalized_host = host.lower().rstrip(".")
    return (
        normalized_host == OPEN_LIBRARY_COVERS_HOST
        or normalized_host == "archive.org"
        or normalized_host.endswith(ARCHIVE_HOST_SUFFIX)
    )


class _SafeCoverRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        destination = urlparse(new_url)
        if (
            destination.scheme != "https"
            or destination.port not in (None, 443)
            or destination.username is not None
            or destination.password is not None
            or not _host_is_allowed(destination.hostname)
        ):
            raise HTTPException(status_code=502, detail="La portada redirigio a un origen no permitido")
        return super().redirect_request(request, response, code, message, headers, new_url)


def _download_open_library_cover(url: str) -> tuple[bytes, str]:
    request = Request(url, headers={"User-Agent": "BibliotecaJheraldin/1.0"})
    opener = build_opener(_SafeCoverRedirectHandler())
    try:
        with opener.open(request, timeout=20) as response:
            final_url = urlparse(response.geturl())
            if final_url.scheme != "https" or not _host_is_allowed(final_url.hostname):
                raise HTTPException(status_code=502, detail="La portada redirigio a un origen no permitido")

            content_type = response.headers.get_content_type()
            if content_type not in PORTADA_CONTENT_TYPES:
                raise HTTPException(status_code=415, detail="La URL no devolvio una portada JPG, PNG o WebP")

            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > PORTADA_MAX_BYTES:
                raise HTTPException(status_code=413, detail="La portada no puede superar 5 MB")
            content = response.read(PORTADA_MAX_BYTES + 1)
            if len(content) > PORTADA_MAX_BYTES:
                raise HTTPException(status_code=413, detail="La portada no puede superar 5 MB")
            if not content:
                raise HTTPException(status_code=400, detail="La portada descargada esta vacia")
            return content, content_type
    except HTTPException:
        raise
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="No se pudo descargar la portada de Open Library") from exc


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


@router.post("/{id}/portada/cloudinary", response_model=LibroResponse)
def importar_portada_cloudinary(id: int, admin: Admin, db: Session = Depends(get_db)):
    libro = db.get(Libro, id)
    if libro is None:
        raise NoEncontrado("Libro no encontrado")

    cloudinary_url = get_settings().cloudinary_url
    if cloudinary_url is None:
        raise HTTPException(status_code=503, detail="Cloudinary no esta configurado en el backend")

    portada_origen = urlparse(libro.portada_url or "")
    if (
        portada_origen.scheme != "https"
        or portada_origen.hostname != OPEN_LIBRARY_COVERS_HOST
        or portada_origen.port not in (None, 443)
        or portada_origen.username is not None
        or portada_origen.password is not None
    ):
        raise HTTPException(
            status_code=409,
            detail="El libro no tiene una portada externa de Open Library pendiente de importar",
        )

    contenido, content_type = _download_open_library_cover(libro.portada_url)
    cloudinary.config(url=cloudinary_url.get_secret_value(), secure=True)
    try:
        data_uri = f"data:{content_type};base64,{base64.b64encode(contenido).decode('ascii')}"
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
        raise HTTPException(status_code=502, detail="No se pudo importar la portada a Cloudinary") from exc

    secure_url = resultado.get("secure_url")
    public_id = resultado.get("public_id")
    secure_host = (urlparse(secure_url or "").hostname or "").lower()
    if not secure_url or not public_id or not secure_host.endswith(".cloudinary.com"):
        raise HTTPException(status_code=502, detail="Cloudinary no devolvio una portada valida")

    libro.portada_url = secure_url
    libro.portada_public_id = public_id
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
