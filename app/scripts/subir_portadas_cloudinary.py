"""Copia las portadas externas del catalogo a Cloudinary y actualiza sus URLs."""
import argparse
from urllib.parse import urlparse

import cloudinary
import cloudinary.exceptions
import cloudinary.uploader
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models.libro import Libro


OPEN_LIBRARY_HOST = "covers.openlibrary.org"
CLOUDINARY_HOST_SUFFIX = ".cloudinary.com"


def es_portada_cloudinary(url: str | None) -> bool:
    if not url:
        return False
    host = (urlparse(url).hostname or "").lower()
    return host.endswith(CLOUDINARY_HOST_SUFFIX)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Muestra cuantas portadas se procesarian sin subir ni modificar datos.",
    )
    args = parser.parse_args()

    cloudinary_url = get_settings().cloudinary_url
    if cloudinary_url is None and not args.dry_run:
        raise SystemExit(
            "Cloudinary no esta configurado. Defina CLOUDINARY_URL en el entorno y vuelva a ejecutar."
        )
    if cloudinary_url is not None:
        cloudinary.config(url=cloudinary_url.get_secret_value(), secure=True)

    with SessionLocal() as db:
        books = db.scalars(select(Libro).where(Libro.portada_url.is_not(None)).order_by(Libro.id)).all()
        pending = [
            book for book in books
            if not (book.portada_public_id and es_portada_cloudinary(book.portada_url))
        ]
        if args.dry_run:
            print("{} portadas pendientes de subir a Cloudinary.".format(len(pending)))
            return

        for book in pending:
            source = urlparse(book.portada_url)
            if source.scheme != "https" or source.hostname != OPEN_LIBRARY_HOST:
                raise SystemExit(
                    "La portada del libro '{}' no usa un origen Open Library permitido.".format(book.titulo)
                )

            try:
                result = cloudinary.uploader.upload(
                    book.portada_url,
                    folder="biblioteca/portadas",
                    public_id="libro_{}".format(book.id),
                    overwrite=True,
                    invalidate=True,
                    resource_type="image",
                    allowed_formats=["jpg", "jpeg", "png", "webp"],
                )
            except cloudinary.exceptions.Error as exc:
                raise RuntimeError(
                    "No se pudo subir la portada de '{}'; corrija el error de Cloudinary y vuelva a ejecutar.".format(
                        book.titulo
                    )
                ) from exc

            secure_url = result.get("secure_url")
            public_id = result.get("public_id")
            if not secure_url or not public_id:
                raise RuntimeError(
                    "Cloudinary no devolvio los datos esperados para la portada de '{}'.".format(book.titulo)
                )

            book.portada_url = secure_url
            book.portada_public_id = public_id
            db.commit()
            print("Portada subida: {}".format(book.titulo))

        print("Proceso finalizado: {} portadas guardadas en Cloudinary.".format(len(pending)))


if __name__ == "__main__":
    main()
