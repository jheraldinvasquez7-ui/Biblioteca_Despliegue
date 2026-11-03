from types import SimpleNamespace

from pydantic import SecretStr

from app.core.security import hashear_password
from app.models.autor import Autor
from app.models.categoria import Categoria
from app.models.libro import Libro
from app.models.usuario import RolUsuario, Usuario


def test_subir_portada_guarda_url_en_libro(client, db, monkeypatch):
    staff = Usuario(
        email="bibliotecario@example.com",
        nombre="Bibliotecario",
        password_hash=hashear_password("BiblioPass123"),
        rol=RolUsuario.bibliotecario,
    )
    book = Libro(
        titulo="Libro de prueba",
        isbn="9781111111111",
        anio_publicacion=2020,
        ejemplares=1,
        autor=Autor(nombre="Autora de prueba"),
        categorias=[Categoria(nombre="Pruebas")],
    )
    db.add_all([staff, book])
    db.commit()
    book_id = book.id
    token = client.post(
        "/api/v1/auth/login",
        data={"username": staff.email, "password": "BiblioPass123"},
    ).json()["access_token"]

    monkeypatch.setattr(
        "app.routes.libros.get_settings",
        lambda: SimpleNamespace(cloudinary_url=SecretStr("cloudinary://key:secret@demo")),
    )
    monkeypatch.setattr("app.routes.libros.cloudinary.config", lambda **kwargs: None)

    def fake_upload(*args, **kwargs):
        return {
            "secure_url": "https://res.cloudinary.com/demo/image/upload/portada.jpg",
            "public_id": f"biblioteca/portadas/libro_{book_id}",
        }

    monkeypatch.setattr(
        "app.routes.libros.cloudinary.uploader.upload",
        fake_upload,
    )

    response = client.put(
        f"/api/v1/libros/{book_id}/portada",
        headers={"Authorization": f"Bearer {token}"},
        files={"archivo": ("portada.png", b"imagen", "image/png")},
    )

    assert response.status_code == 200, response.text
    assert response.json()["portada_url"].startswith("https://res.cloudinary.com/")
    db.refresh(book)
    assert book.portada_public_id == f"biblioteca/portadas/libro_{book_id}"


def test_subir_portada_rechaza_archivo_no_imagen(client, db):
    staff = Usuario(
        email="bibliotecario@example.com",
        nombre="Bibliotecario",
        password_hash=hashear_password("BiblioPass123"),
        rol=RolUsuario.bibliotecario,
    )
    book = Libro(
        titulo="Libro de prueba",
        isbn="9781111111111",
        anio_publicacion=2020,
        ejemplares=1,
        autor=Autor(nombre="Autora de prueba"),
        categorias=[Categoria(nombre="Pruebas")],
    )
    db.add_all([staff, book])
    db.commit()
    token = client.post(
        "/api/v1/auth/login",
        data={"username": staff.email, "password": "BiblioPass123"},
    ).json()["access_token"]

    response = client.put(
        f"/api/v1/libros/{book.id}/portada",
        headers={"Authorization": f"Bearer {token}"},
        files={"archivo": ("nota.txt", b"texto", "text/plain")},
    )

    assert response.status_code == 415